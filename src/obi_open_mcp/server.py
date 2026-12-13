"""本地 MCP stdio 入口。查询函数只使用公开库的字段，可供离线页面生成器调用。"""
import hashlib
from importlib import metadata as importlib_metadata
import json
from pathlib import Path
import re
import sqlite3
import sys

APP_ID = 0x4F424931
VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
RESOURCE = "obi://sources-and-rights"
EXCLUSIONS = "本版提供 OBIMD、SEOBI 与《说文》的授权内容。原图请回权威平台核验。"
CLUE = "本项目基于《说文》原文提取的启发式线索"
LAYOUT = "仅含标注坐标与标准子字形映射，不含拓片/摹本原图。"
MISS = "未命中不代表未识或不存在。"
BOUNDARIES = {
    "PLATFORM_REF_STANDARD_HAN": "平台提供标准汉字作为检索参考，释读须另查文献。",
    "PLATFORM_UNEXPLAINED": "上游平台标注为未释，不代表学界公认未识。",
    "PLATFORM_REF_NONSTANDARD": "平台参考值为非标准码位或缺映射，不能据此认定未识。",
    "NO_MATCH": MISS,
    "NOT_APPLICABLE": "此项返回资料记录，不作单字释读判断。",
}
USAGE = "引用时仅用候选、线索或假说。"
HEAD = re.compile(r"OBIMD_M:[a-zA-Z0-9]{10}")
PIECE = re.compile(r"H(?:D)?[0-9]{1,8}")
THEMES = ("ritual","rain","spatial","war","agriculture")
ENTITY_TYPES = ("human","ancestor","deity")
KINDS = ("A1","A2","A3","B","F1_slot")
NEGATIONS = "不弗勿毋弜亡弱"
COVERAGE = ("开放子集共 10,077 片（按片号推断《合集》9,913 片、《花东》164 片），"
            "17,150 条卜辞句，3,943 个主字头中有 1,730 个在本子集片上有出现记录。"
            "本子集只覆盖已著录甲骨的一部分，未收拓片原图与释读结论。")
ANNOTATION_NOTE = "SEOBI 仅正向标注主题，未标不能视为无关。实体含规则自动抽取项，rule_hit 与 confidence 沿用上游。"
SID = re.compile(r"HD?[0-9]{1,8}#[0-9]{1,8}")
SRC = ("OBIMD", "SEOBI", "SHUOWEN")


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def rows(db, sql, params=()):
    return [dict(r) for r in db.execute(sql, params)]


def head_ids(db, term):
    if HEAD.fullmatch(term) or re.fullmatch(r"[a-zA-Z0-9]{10}", term):
        cid = term if HEAD.fullmatch(term) else "OBIMD_M:" + term
        return [r[0] for r in db.execute("SELECT char_id FROM characters WHERE char_id=?", (cid,))]
    if len(term) != 1:
        raise ValueError("请输入单字、字头号或十位原编号。")
    return [r[0] for r in db.execute("""SELECT m.char_id FROM character_modern_index m
        JOIN characters c USING(char_id) WHERE m.modern_char=? GROUP BY m.char_id
        ORDER BY c.on_piece_flag DESC, min(CASE m.match_source WHEN 'codepoint' THEN 0 ELSE 1 END),m.char_id""", (term,))]


def character(db, cid):
    head = dict(db.execute("SELECT * FROM characters WHERE char_id=?", (cid,)).fetchone())
    head["transcription"] = json.loads(head.pop("transcription_json") or "[]")
    head["glyph_code_points"] = json.loads(head.pop("glyph_code_points_json") or "[]")
    head["glyphs"] = rows(db, """SELECT glyph_id,sub_char_code,rel_image_path,image_sha256 FROM glyphs_std
        WHERE char_id=? ORDER BY sub_char_code""", (cid,))
    head["counts"] = dict(db.execute("""SELECT count(*) AS occurrences, count(DISTINCT piece_id) AS pieces,
        count(DISTINCT sentence_id) AS sentence_groups,
        count(DISTINCT CASE WHEN group_type='卜辞句' THEN sentence_id END) AS inscription_sentences,
        count(DISTINCT CASE WHEN strict_target THEN sentence_id END) AS strict_sentences,
        count(DISTINCT CASE WHEN relaxed_target THEN sentence_id END) AS relaxed_sentences
        FROM public_positions WHERE char_id=?""", (cid,)).fetchone())
    head["periods"] = rows(db, """SELECT seobi_period_class,period_major_group,count(*) AS occurrences,
        min(sentence_id) AS example_sentence_id,
        count(DISTINCT sentence_id) AS sentences,count(DISTINCT piece_id) AS pieces FROM public_positions
        WHERE char_id=? AND group_type='卜辞句' GROUP BY seobi_period_class,period_major_group
        ORDER BY occurrences DESC,seobi_period_class,period_major_group""", (cid,))
    return head


def collocates(db, cid, limit):
    # 每个目标上下文只参与一次；两条例句取自同一对前后邻字。
    exact = rows(db, """WITH contexts AS (
        SELECT prev_char_id,next_char_id,min(sentence_id) AS target_sentence_id
        FROM occurrences WHERE char_id=:cid AND
        (prev_char_id GLOB 'OBIMD_M:*' OR next_char_id GLOB 'OBIMD_M:*')
        GROUP BY prev_char_id,next_char_id), matches AS (
        SELECT o.char_id,k.prev_char_id,k.next_char_id,k.target_sentence_id,min(o.sentence_id) AS example_sentence_id,
            count(*) AS frequency FROM contexts k CROSS JOIN occurrences o USING(prev_char_id,next_char_id)
        WHERE o.char_id IS NOT NULL AND o.char_id<>:cid GROUP BY o.char_id,k.prev_char_id,k.next_char_id),
        ranked AS (SELECT *,sum(frequency) OVER (PARTITION BY char_id) AS occurrences,
            count(*) OVER (PARTITION BY char_id) AS shared_slots,row_number() OVER
            (PARTITION BY char_id ORDER BY frequency DESC,prev_char_id,next_char_id) AS sample FROM matches)
        SELECT r.char_id,c.platform_reference_char,r.occurrences,r.shared_slots,r.prev_char_id,r.next_char_id,
            r.target_sentence_id,r.example_sentence_id FROM ranked r JOIN characters c USING(char_id)
        WHERE sample=1 ORDER BY occurrences DESC,shared_slots DESC,r.char_id LIMIT :lim""", {"cid": cid, "lim": limit+1})
    groups = {"same_slot": exact}
    for group, col in (("left", "prev_char_id"), ("right", "next_char_id")):
        groups[group] = rows(db, f"""SELECT c.char_id,c.platform_reference_char,count(*) AS occurrences,
            min(o.sentence_id) AS target_sentence_id,min(o.sentence_id) AS example_sentence_id
            FROM occurrences o JOIN characters c ON c.char_id=o.{col} WHERE o.char_id=?
            GROUP BY c.char_id ORDER BY occurrences DESC,c.char_id LIMIT ?""", (cid, limit+1))
    truncated = any(len(group) > limit for group in groups.values())
    return {name: group[:limit] for name, group in groups.items()}, truncated


SENTENCE_FIELDS = """s.sentence_id,s.piece_id,s.group_index,s.group_type,s.obimd_text_ref,
    s.seobi_sentence_simple,s.seobi_period_class,s.period_major_group,s.is_complete_strict,s.is_complete_relaxed"""


def search(db, args, build_id, limit):
    filters = {k: args[k].strip() for k in ("char_id", "text_contains", "piece_id", "period_class", "theme", "entity_type")
               if args.get(k) and args[k].strip()}
    if not filters:
        raise ValueError("至少提供字头、字串、片号、类组、主题或实体类型。")
    clauses = ["s.group_type='卜辞句'"]
    params = dict(filters)
    if "char_id" in filters:
        check_head(filters["char_id"])
        clauses.append("s.sentence_id IN (SELECT sentence_id FROM occurrences WHERE char_id=:char_id)")
    if "piece_id" in filters:
        check_piece(filters["piece_id"])
        clauses.append("s.piece_id=:piece_id")
    if "text_contains" in filters:
        clauses.append("(instr(s.obimd_text_ref,:text_contains)>0 OR instr(s.seobi_sentence_simple,:text_contains)>0)")
    if "period_class" in filters:
        clauses.append("(s.seobi_period_class=:period_class OR s.period_major_group=:period_class)")
    clauses.extend(annotation_filters(filters))
    summary = totals(db, " FROM sentences s WHERE " + " AND ".join(clauses), params)
    signature = hashlib.sha256(compact([build_id, filters]).encode()).hexdigest()[:16]
    cursor = args.get("cursor")
    if cursor is not None:
        match = re.fullmatch(r"([0-9a-f]{16}):(HD?[0-9]{1,8}#[0-9]+)", cursor)
        if not match or match[1] != signature:
            raise ValueError("游标与当前版本或检索条件不符。")
        clauses.append("s.sentence_id>:last")
        params["last"] = match[2]
    params["lim"] = limit+1
    items = rows(db, "SELECT "+SENTENCE_FIELDS+" FROM sentences s WHERE "+" AND ".join(clauses)
                 +" ORDER BY s.sentence_id LIMIT :lim", params)
    more = len(items) > limit
    return items[:limit], more, signature+":"+items[limit-1]["sentence_id"] if more else None, summary


def annotation_filters(args):
    clauses = []
    if args.get("theme"):
        clauses.append("EXISTS (SELECT 1 FROM sentence_themes t WHERE t.sentence_id=s.sentence_id AND t.theme=:theme)")
    fields = [k for k in ("entity_type","entity_subtype","entity_role","canonical_name") if args.get(k)]
    if fields:
        predicate = " AND ".join("m."+key+"=:"+key for key in fields)
        clauses.append("EXISTS (SELECT 1 FROM entity_mentions m WHERE m.sentence_id=s.sentence_id AND "+predicate+")")
    return clauses


def totals(db, scope, params):
    return dict(db.execute("SELECT count(*) AS total_matches,count(DISTINCT s.piece_id) AS distinct_pieces,"
                           "count(DISTINCT s.same_text_group_id) AS distinct_texts"+scope, params).fetchone())


def distinct_values(db, table, column):
    return [r[0] for r in db.execute(f"SELECT DISTINCT {column} FROM {table} WHERE {column} IS NOT NULL ORDER BY 1")]


def describe(db, build_id):
    tables = [r[0] for r in db.execute("SELECT name FROM sqlite_schema WHERE type='table' ORDER BY name")]
    enums = {col:distinct_values(db,"entity_mentions",col) for col in
             ("entity_phase","entity_type","entity_subtype","entity_role","rule_hit","confidence")}
    for col in ("seobi_period_class","period_major_group"):
        enums[col] = distinct_values(db,"sentences",col)
    enums.update(theme=THEMES, parallel_kind=KINDS, negation=list(NEGATIONS))
    return {"build_id":build_id, "database_schema_version":db.execute("PRAGMA user_version").fetchone()[0],
            "table_rows":{t:db.execute('SELECT count(*) FROM "'+t.replace('"','""')+'"').fetchone()[0] for t in tables},
            "coverage":{"pieces":10077,"heji_pieces":9913,"huadong_pieces":164,"inscription_sentences":17150,
                        "attested_heads":1730,"catalog_heads":3943},
            "coverage_note":COVERAGE, "enums":enums, "annotation_note":ANNOTATION_NOTE,
            "parallel_rules":{"A1":"规则识别的同版正反对贞候选","A2":"同版单槽替换","A3":"同版双槽或高重合",
                              "B":"跨片单槽模板，每组可有多个句对","F1_slot":"同版 A2 双向字位见证"},
            "lexicon_validation":"两端均落入小词表的子集核验为 A2 13/14、B 33/44；A1、A3 未作抽检，全库准确率尚未测定。",
            "usage_boundary":"仅发布辞例、标注与可复核线索。平台标未释须另核文献，禁止据命中记录给出释读结论。"}


def search_annotations(db, args, limit):
    clauses = ["s.group_type='卜辞句'", *annotation_filters(args)]
    if args.get("period_class"):
        clauses.append("(s.seobi_period_class=:period_class OR s.period_major_group=:period_class)")
    flagged = """ FROM occurrences o JOIN characters c USING(char_id)
                  WHERE o.sentence_id=s.sentence_id AND c.platform_unexplained_flag=1"""
    if args.get("unexplained_only"):
        clauses.append("EXISTS (SELECT 1"+flagged+")")
    scope = " FROM sentences s WHERE "+" AND ".join(clauses)
    cohort = "WITH cohort AS (SELECT s.*"+scope+") "
    counts = totals(db,scope,args)
    counts["corpus_sentences"] = db.execute("SELECT count(*) FROM sentences WHERE group_type='卜辞句'").fetchone()[0]
    result = {"mode":args.get("mode","summary"),"summary":counts,"coverage_note":COVERAGE,
              "annotation_note":ANNOTATION_NOTE, "interpretation_note":"出现在祭祀句中的未释字不因此获得祭名释义。"}
    metrics = """count(DISTINCT s.sentence_id) AS sentences,count(DISTINCT s.piece_id) AS pieces,
                 count(DISTINCT s.same_text_group_id) AS distinct_texts,min(s.sentence_id) AS example_sentence_id"""
    for key,table,columns in (("themes","sentence_themes",("theme",)),
                               ("entities","entity_mentions",("entity_type","entity_subtype","entity_role"))):
        conditions = [f"a.{c}=:{c}" for c in (*columns,"canonical_name") if c in args and args[c] and
                      (c!="canonical_name" or key=="entities")]
        group = ",".join("a."+c for c in columns)
        result[key] = rows(db,cohort+"SELECT "+group+", count(*) AS annotation_rows,"+metrics+
            " FROM cohort s JOIN "+table+" a USING(sentence_id)"+
            (" WHERE "+" AND ".join(conditions) if conditions else "")+" GROUP BY "+group+" ORDER BY "+group,args)
    result["representative_sentence_ids"] = [r[0] for r in db.execute("SELECT s.sentence_id"+scope+
        " ORDER BY s.sentence_id LIMIT 5",args)]
    if args.get("unexplained_only"):
        result["unexplained_heads"] = rows(db,cohort+"SELECT c.char_id,"+metrics+
            """ FROM cohort s JOIN occurrences o USING(sentence_id) JOIN characters c USING(char_id)
                WHERE c.platform_unexplained_flag=1 GROUP BY c.char_id ORDER BY c.char_id""",args)
        counts["distinct_unexplained_heads"] = len(result["unexplained_heads"])
    if args.get("negation_breakdown"):
        parts = rows(db,cohort+"SELECT c.platform_reference_char AS word,"+metrics+
            """ FROM cohort s JOIN occurrences o USING(sentence_id) JOIN characters c USING(char_id)
                WHERE c.platform_reference_char IN ('不','弗','勿','毋','弜','亡','弱')
                GROUP BY c.platform_reference_char""",args)
        by_word = {r["word"]:r for r in parts}
        result["negation_breakdown"] = [by_word.get(w,dict(word=w,sentences=0,pieces=0,distinct_texts=0,
                                                          example_sentence_id=None)) for w in NEGATIONS]
        result["negation_note"] = "按 OBIMD 字位参考字逐词去重计句、片及不同释文；同句可含多个否定字。"
    more = False
    if result["mode"] == "records":
        offset = args.get("offset",0)
        if offset < 0:
            raise ValueError("起始位置须为非负整数。")
        items = rows(db,"SELECT "+SENTENCE_FIELDS+scope+" ORDER BY s.sentence_id LIMIT :n OFFSET :offset",
                     {**args,"n":limit,"offset":offset})
        for item in items:
            for table in ("sentence_themes","entity_mentions"):
                item[table] = rows(db,"SELECT * FROM "+table+" WHERE sentence_id=? ORDER BY 1",(item["sentence_id"],))
            if args.get("unexplained_only"):
                item["unexplained_char_ids"] = [r[0] for r in db.execute(
                    "SELECT DISTINCT o.char_id FROM occurrences o JOIN characters c USING(char_id) "
                    "WHERE o.sentence_id=? AND c.platform_unexplained_flag=1 ORDER BY 1",(item["sentence_id"],))]
        result["records"] = items
        result["records_note"] = "先按条件选句，再随每句列出该句的全部上游主题和实体记录。"
        more = offset + len(items) < counts["total_matches"]
        result["next_offset"] = offset + len(items) if more else None
    return result, more


def parallel_records(db, args, build_id, limit):
    pid,sid,cid,kind = (args.get(k) for k in ("piece_id","sentence_id","char_id","kind"))
    if not any((pid,sid,cid,kind)):
        raise ValueError("请指定片号、句号、字头或辞例类型。")
    if pid:
        check_piece(pid)
    if sid and (not SID.fullmatch(sid) or pid and sid.split("#")[0]!=pid):
        raise ValueError("句号无效或与片号不相符。")
    if cid:
        check_head(cid)
    result = []
    def add(k, left, right, edits, rule, metadata):
        def endpoint(sid):
            return dict(db.execute("SELECT "+SENTENCE_FIELDS+" FROM sentences s WHERE sentence_id=?",(sid,)).fetchone())
        result.append({**metadata,"kind":k,"left":endpoint(left),"right":endpoint(right),"edits":edits,
                       "rule_version":rule,"citation":{"build_id":build_id,"sentence_ids":[left,right],
                       "occ_ids":[o for e in edits for o in (e["left_occ_id"],e["right_occ_id"]) if o is not None],
                       "sources":["OBIMD","SEOBI"]}})

    params = {**args,"n":limit+1}
    edit_cols = "step,left_char_id,right_char_id,left_occ_id,right_occ_id,same_sub_label,negation_edit"
    for k in ([kind] if kind else KINDS):
        remaining = limit+1-len(result)
        if not remaining:
            break
        where = []
        if k in KINDS[:3] or k=="F1_slot":
            oriented = k=="F1_slot"
            where = ["p.kind=:k"]
            if pid:
                where.append("p.piece_id=:piece_id")
            if sid:
                where.append(":sentence_id IN (p.lsid,p.rsid)")
            if cid:
                where.append("f.target_char_id=:char_id" if oriented else
                    """EXISTS (SELECT 1 FROM occurrences o WHERE o.char_id=:char_id AND o.sentence_id IN (p.lsid,p.rsid))""")
            query = ("SELECT p.*,f.* FROM parallel_a_pairs p JOIN parallel_f1_slot f USING(aid)" if oriented else
                     "SELECT p.* FROM parallel_a_pairs p")
            pairs = rows(db,query+" WHERE "+" AND ".join(where)+" ORDER BY p.aid"+
                         (",f.target_occ_id" if oriented else "")+" LIMIT :n",
                         {**params,"k":"A2" if oriented else k,"n":remaining})
            for pair in pairs:
                edits = rows(db,"SELECT "+edit_cols+" FROM parallel_a_edits WHERE aid=? ORDER BY step",(pair["aid"],))
                left, right = pair["lsid"], pair["rsid"]
                if oriented:
                    if pair["target_sid"]!=left:
                        for edit in edits:
                            for key in ("occ_id","char_id"):
                                lk,rk = "left_"+key,"right_"+key
                                edit[lk],edit[rk] = edit[rk],edit[lk]
                    left,right = pair["target_sid"],pair["peer_sid"]
                meta = {c:pair[c] for c in ("aid","shared","negation_diff","jaccard","lcs_ratio","has_gap","has_review")}
                add(k,left,right,edits,pair["rule_version"],meta)
        else:
            if cid:
                where.append(":char_id IN (b.left_char_id,b.right_char_id)")
            anchor = "sentence_id=:sentence_id" if sid else "piece_id=:piece_id" if pid else ""
            if anchor:
                where.append("EXISTS (SELECT 1 FROM parallel_clauses c WHERE "+anchor+
                             " AND c.form_sig IN (b.left_form_sig,b.right_form_sig))")
            query = "SELECT b.* FROM parallel_b_pairs b"+(" WHERE "+" AND ".join(where) if where else "")+" ORDER BY bid"
            for pair in db.execute(query,params):
                if anchor:
                    # A stored representative need not contain the requested piece. Reconstruct an
                    # actual cross-piece witness at its exact core offset for either template end.
                    witnesses = db.execute("""SELECT l.sentence_id,r.sentence_id,lo.occ_id,ro.occ_id
                        FROM parallel_clauses l JOIN parallel_clauses r ON r.piece_id<>l.piece_id
                        JOIN occurrences lo ON lo.sentence_id=l.sentence_id AND lo.sorted_pos=l.core_start+:slot
                        JOIN occurrences ro ON ro.sentence_id=r.sentence_id AND ro.sorted_pos=r.core_start+:slot
                        WHERE l.form_sig=:left_form_sig AND r.form_sig=:right_form_sig AND (l."""+anchor+
                        " OR r."+anchor+") ORDER BY l.sentence_id,r.sentence_id LIMIT 1",{**dict(pair),**params})
                else:
                    witnesses = db.execute("""SELECT lsid,rsid,left_occ_id,right_occ_id FROM parallel_b_witnesses
                                               WHERE bid=? ORDER BY witness_ord LIMIT 1""",(pair["bid"],))
                witness = witnesses.fetchone()
                if not witness:
                    continue
                left,right,lo,ro = witness
                neg = db.execute("""SELECT count(*) FROM characters WHERE char_id IN (?,?)
                                      AND platform_reference_char IN ('不','弗','勿','毋','弜','亡','弱')""",
                                 (pair["left_char_id"],pair["right_char_id"])).fetchone()[0]
                edits = [dict(step=pair["slot"],left_char_id=pair["left_char_id"],right_char_id=pair["right_char_id"],
                              left_occ_id=lo,right_occ_id=ro,negation_edit=int(bool(neg)))]
                meta = {c:pair[c] for c in ("bid","slot","pattern_df","slot_specificity","cross_book","cross_period",
                                             "pieces","texts","sentence_pairs","has_gap")}
                add(k,left,right,edits,pair["rule_version"],meta)
                if len(result)>limit:
                    break
    return {"pairs":result[:limit],"coverage_note":COVERAGE,
            "witness_note":"B 每组展示一对可回查的跨片见证。片号或句号可定位到该组的其他成员。"},len(result)>limit


def catalog_ref(pid):
    match = PIECE.fullmatch(pid)
    if not match:
        raise ValueError("片号无效。")
    hd = pid.startswith("HD")
    return ("《花东》" if hd else "《合集》")+str(int(pid[2:] if hd else pid[1:]))


def citation(db, build_id, args, credits):
    pid, sid, cid = (args.get(k) for k in ("piece_id","sentence_id","char_id"))
    if not any((pid,sid,cid)):
        raise ValueError("请指定片号、句号或字头。")
    if sid:
        if not SID.fullmatch(sid) or not db.execute("SELECT 1 FROM sentences WHERE sentence_id=?",(sid,)).fetchone():
            raise ValueError("句号无记录。")
        if pid and pid != sid.split("#")[0]:
            raise ValueError("片号与句号归属不同。")
        pid = sid.split("#")[0]
    if pid:
        check_piece(pid)
        if not db.execute("SELECT 1 FROM pieces WHERE piece_id=?",(pid,)).fetchone():
            raise ValueError("片号无记录。")
    if cid:
        check_head(cid)
        if not db.execute("SELECT 1 FROM characters WHERE char_id=?",(cid,)).fetchone():
            raise ValueError("字头无记录。")
    keys = {k:v for k,v in (("piece_id",pid),("sentence_id",sid),("char_id",cid)) if v}
    terms = [k+"=:"+k for k in keys]
    occs = args.get("occ_ids")
    params = dict(keys)
    if occs is not None:
        if not occs or len(set(occs)) != len(occs):
            raise ValueError("字位号须为非空且无重复的列表。")
        names = ["o"+str(i) for i in range(len(occs))]
        terms.append("occ_id IN ("+",".join(":"+n for n in names)+")")
        params.update(zip(names,occs))
    # A bare head cites one example and explicitly labels its scope.
    only_head = bool(cid and not sid and not pid and occs is None)
    refs = rows(db,"SELECT occ_id,sentence_id,piece_id FROM occurrences WHERE "+" AND ".join(terms)+
                " ORDER BY piece_id,sentence_id,sorted_pos"+(" LIMIT 1" if only_head else ""),params)
    if (occs is not None and len(refs)!=len(occs)) or (cid and pid and not refs):
        raise ValueError("所给字位或字头不属于指定记录。")
    pids = sorted({r["piece_id"] for r in refs} | ({pid} if pid else set()))
    sids = sorted({r["sentence_id"] for r in refs} | ({sid} if sid else set()))
    if pid and not sid and not cid and occs is None:
        sids = [r[0] for r in db.execute("SELECT sentence_id FROM sentences WHERE piece_id=? ORDER BY group_index",(pid,))]
    attribution = [credits[k]["attribution_text"] for k in SRC[:2]]
    record = {"build_id":build_id,**keys,"piece_ids":pids,"catalog_references":[catalog_ref(p) for p in pids],
              "sentence_ids":sids,"occ_ids":[r["occ_id"] for r in refs],"upstream_attribution":attribution,
              "coverage_note":COVERAGE,"verification_note":"著录系列按片号前缀推断，请回原资料核验。"}
    fields = ["甲骨文辞例开放检索库", "构建 "+build_id, *record["catalog_references"], *pids, *sids]
    if cid:
        fields.append(cid)
        if only_head:
            record["locator_note"] = "列一个代表字位。" if refs else "当前子集中未见片上字位。"
    if refs:
        fields.append(("代表字位 " if only_head else "字位 ")+", ".join(str(r["occ_id"]) for r in refs))
    return {"citation_text":" · ".join(fields)+"。\n"+"\n".join([*attribution,COVERAGE,record["verification_note"]]),
            "machine_readable":record}


def layout(db, pid):
    r = db.execute("SELECT * FROM pieces WHERE piece_id=?", (pid,)).fetchone()
    if not r:
        return {"found": False, "statement_zh": MISS}
    piece = dict(r)
    for key in ("seobi_period_class", "period_major_group"):
        piece[key] = json.loads(piece[key] or "{}")
    groups = rows(db, f"SELECT {SENTENCE_FIELDS} FROM sentences s WHERE s.piece_id=? ORDER BY s.group_index", (pid,))
    by_id = {g["sentence_id"]: g for g in groups}
    for g in groups:
        g["positions"] = []
    for pos in rows(db, """SELECT o.occ_id,o.sentence_id,o.sorted_pos,o.order_number,o.char_id,
            c.platform_reference_char,o.sub_label AS sub_char_code,o.bbox_position,g.rel_image_path
            FROM occurrences o LEFT JOIN characters c USING(char_id)
            LEFT JOIN glyphs_std g ON g.sub_char_code=o.sub_label AND g.char_id=o.char_id
            WHERE o.piece_id=? ORDER BY o.sentence_id,o.sorted_pos""", (pid,)):
        pos["bbox_position"] = json.loads(pos["bbox_position"])
        by_id[pos["sentence_id"]]["positions"].append(pos)
    return {"found": True, "piece": piece, "sentences": groups, "statement_zh": LAYOUT}


def dictionary(db, query, mode):
    if len(query) != 1 or query in "*%_":
        raise ValueError("字书检索需要一个字。")
    if mode == "component":
        hits = rows(db, """SELECT shuowen_id,wordhead,component_char FROM shuowen_component_index
            WHERE component_char=? ORDER BY shuowen_id LIMIT 21""", (query,))
    else:
        hits = rows(db, """SELECT e.shuowen_id,e.wordhead,e.radical,e.volume,e.explanation,e.pronunciation,
            e.components_json,e.phonetic_clue,k.match_source FROM shuowen_lookup_index k
            JOIN shuowen_entries e USING(shuowen_id) WHERE k.lookup_char=?
            ORDER BY (k.match_source='wordhead') DESC,e.shuowen_id LIMIT 21""", (query,))
        for row in hits:
            row["components"] = json.loads(row.pop("components_json"))
    return {"found": bool(hits), "entries": hits[:20], "phonetic_clue_note": CLUE,
            "attribution": "Copyright [2019] [Shuowen.org] · Apache-2.0"}, len(hits) > 20


def check_head(cid):
    if not HEAD.fullmatch(cid):
        raise ValueError("请输入公开字头编号。")


def check_piece(pid):
    if not PIECE.fullmatch(pid):
        raise ValueError("片号格式应为 H 或 HD 加数字。")


def tool(name, description, props, required=()):
    return {"name": name, "description": description + USAGE,
            "inputSchema": {"type": "object", "properties": props, "required": list(required), "additionalProperties": False}}


STRING = {"type": "string", "maxLength": 160}
OPTIONAL_STRING = {"type": ["string","null"], "maxLength": 160}
INTEGER = {"type": "integer"}
BOOLEAN = {"type":"boolean"}
def choice(values):
    return {"type":"string","enum":list(values)}

TOOLS = [
    tool("lookup_character", "按单字、字头号或原编号查字形、出现统计与类组。", {"query": STRING}, ["query"]),
    tool("search_inscriptions", "至少给一个条件，按字头、字串、片号或类组查卜辞，每页最多二十句。",
         {**dict.fromkeys(("char_id", "text_contains", "piece_id", "period_class", "cursor"), OPTIONAL_STRING), "theme":choice(THEMES),"entity_type":choice(ENTITY_TYPES),"page_size": INTEGER}),
    tool("slot_and_collocates", "按字头查同位置字、左右邻字和可回查的例句。", {"char_id": STRING, "limit": INTEGER}, ["char_id"]),
    tool("get_piece_layout", "查一片的标注、字序与标准字形相对路径。", {"piece_id": STRING}, ["piece_id"]),
    tool("shuowen_lookup", "查《说文》条目或按构件反查。", {"query": STRING, "mode": {"type": "string", "enum": ["char","component"]}}, ["query"]),
    tool("sources_and_rights", "取得公开数据的来源、版本、许可、署名与收录边界。", {}),
]
TOOLS.extend([
    tool("describe_schema","返回构建版本、覆盖范围、表行数、枚举与证据边界。",{}),
    tool("parallel_clauses","查同版及跨片平行辞例、原释文与差异字位（每页上限 50）。",
         {**dict.fromkeys(("piece_id","sentence_id","char_id"),STRING),"kind":choice(KINDS),"limit":INTEGER}),
    tool("search_themes_and_entities","按正向主题、实体及类组查完整分母或分页列出记录，可统计否定字和平台标未释字头。",
         {"mode":choice(("summary","records")),"theme":choice(THEMES),"entity_type":choice(ENTITY_TYPES),
          **dict.fromkeys(("entity_subtype","entity_role","canonical_name","period_class"),STRING),
          "unexplained_only":BOOLEAN,"negation_breakdown":BOOLEAN,"limit":INTEGER,"offset":INTEGER}),
    tool("format_citation","生成带版本、著录号、句号、字位及上游署名的引文。",
         {**dict.fromkeys(("piece_id","sentence_id","char_id"),STRING),
          "occ_ids":{"type":"array","items":{"type":"integer","minimum":1},"minItems":1,"maxItems":512,"uniqueItems":True}}),
])
SPECS = {t["name"]: t["inputSchema"] for t in TOOLS}
RIGHTS_RESOURCE = {"uri": RESOURCE, "name": "sources-and-rights", "description": "来源、版本、许可与引用格式", "mimeType": "application/json"}


def validate_args(name, args):
    schema = SPECS[name]
    if not isinstance(args, dict) or args.keys() - schema["properties"].keys() or set(schema["required"]) - args.keys():
        raise ValueError("工具参数缺失或含未登记的参数。")
    for k, v in args.items():
        spec = schema["properties"][k]
        if isinstance(spec["type"], list) and v is None:
            continue
        if spec["type"] == "boolean":
            if type(v) is not bool:
                raise ValueError("开关参数须为布尔值。")
        elif spec["type"] == "array":
            if not isinstance(v,list) or not 1 <= len(v) <= 512 or any(type(x) is not int or not 0 < x < 2**63 for x in v):
                raise ValueError("字位号列表无效。")
        elif spec["type"] != "integer":
            if not isinstance(v, str) or len(v)>160 or not v.strip() and k in schema["required"]:
                raise ValueError("文本参数无效。")
            if "enum" in spec and v not in spec["enum"]:
                raise ValueError("查字模式无效。")
        elif type(v) is not int or not -(2**63) <= v < 2**63:
            raise ValueError("数量参数须为整数。")


class PublicService:
    def __init__(self, path, expected_sha256=None):
        path = path.resolve(strict=True)
        manifest_path = path.parent / "manifest.json"
        manifest = json.loads(manifest_path.read_bytes()) if manifest_path.is_file() else None
        if manifest is None and expected_sha256 is None:
            raise ValueError("单文件使用请提供发行 SHA-256。")
        with path.open("rb") as file:
            hasher = hashlib.sha256()
            for block in iter(lambda:file.read(1024*1024), b""):
                hasher.update(block)
            digest = hasher.hexdigest()
        if (expected_sha256 is not None and expected_sha256.lower()!=digest
                or manifest is not None and (manifest["database_sha256"]!=digest or manifest["build_id"]!=digest[:12])):
            raise ValueError("请使用同一构建的清洁库和清单。")
        self.dataset = {"build_id":digest[:12],"built_at":manifest["built_at"] if manifest is not None else None}
        self.db = sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1", uri=True)
        try:
            self.db.execute("PRAGMA temp_store=MEMORY")
            self.db.execute("PRAGMA query_only=ON")
            self.db.execute("PRAGMA trusted_schema=OFF")
            self.db.row_factory = sqlite3.Row
            if self.db.execute("PRAGMA application_id").fetchone()[0]!=APP_ID:
                raise ValueError("数据库缺少本库格式标记。")
            self.sources = {s["source_id"]: s for s in rows(self.db, "SELECT * FROM sources ORDER BY source_id")}
            if set(self.sources) != set(SRC):
                raise ValueError("清洁库来源不符。")
        except Exception:
            self.db.close()
            raise

    def call(self, name, args):
        validate_args(name, args)
        db = self.db
        limit = max(1, min(50 if name in ("parallel_clauses","search_themes_and_entities") else 20, args.get("page_size", args.get("limit", 20))))
        more, cursor, boundary = False, None, "NOT_APPLICABLE"
        evidence = []
        if name == "lookup_character":
            ids = head_ids(db, args["query"].strip())
            result = {"found": False, "statement_zh": MISS}
            boundary = "NO_MATCH"
            if ids:
                result = {"found": True, **character(db, ids[0]), "matching_char_ids": ids}
                boundary = result["boundary_code"]
            evidence = [("result", "OBIMD", ids),
                        ("result.glyphs", "OBIMD", [str(g["glyph_id"]) for g in result.get("glyphs", [])]),
                        ("result.periods", "SEOBI", [p["example_sentence_id"] for p in result.get("periods", [])])]
        elif name == "search_inscriptions":
            items, more, cursor, summary = search(db, args, self.dataset["build_id"], limit)
            result = {"found":bool(items),"sentences":items,"summary":summary,"coverage_note":COVERAGE,"annotation_note":ANNOTATION_NOTE}
            evidence = [("result.sentences", src, [i["sentence_id"] for i in items]) for src in SRC[:2]]
        elif name == "slot_and_collocates":
            cid = args["char_id"]
            check_head(cid)
            known = db.execute("SELECT boundary_code FROM characters WHERE char_id=?", (cid,)).fetchone()
            groups, more = collocates(db, cid, limit)
            result = {"found": bool(known), **groups}
            boundary = known[0] if known else "NO_MATCH"
            ids = [g[k] for group in groups.values() for g in group for k in ("target_sentence_id","example_sentence_id")]
            evidence = [("result", "OBIMD", list(dict.fromkeys(ids)))]
        elif name == "get_piece_layout":
            pid = args["piece_id"].strip()
            check_piece(pid)
            result = layout(db, pid)
            ids = [pid] if result["found"] else []
            evidence = [("result.piece", "OBIMD", ids), ("result.sentences", "SEOBI",
                        [s["sentence_id"] for s in result.get("sentences", []) if s["seobi_period_class"]])]
        elif name == "shuowen_lookup":
            result, more = dictionary(db, args["query"].strip(), args.get("mode", "char"))
            evidence = [("result.entries", "SHUOWEN", [str(i["shuowen_id"]) for i in result["entries"]])]
        elif name == "describe_schema":
            result = describe(db,self.dataset["build_id"])
            evidence = [("result.table_rows",src,[src]) for src in SRC]
        elif name == "parallel_clauses":
            result,more = parallel_records(db,args,self.dataset["build_id"],limit)
            ids = list(dict.fromkeys(sid for r in result["pairs"] for sid in r["citation"]["sentence_ids"]))
            evidence = [("result.pairs",src,ids) for src in SRC[:2]]
        elif name == "search_themes_and_entities":
            result,more = search_annotations(db,args,limit)
            evidence = [("result.summary",src,result["representative_sentence_ids"]) for src in SRC[:2]]
        elif name == "format_citation":
            result = citation(db,self.dataset["build_id"],args,self.sources)
            loc = result["machine_readable"]
            ids = loc["sentence_ids"] or loc["piece_ids"] or [args["char_id"]]
            evidence = [("result.machine_readable",src,ids) for src in SRC[:2]]
        else:
            result = {"sources":list(self.sources.values()),"coverage_statement":EXCLUSIONS,
                      "coverage_note":COVERAGE,"annotation_note":ANNOTATION_NOTE}
            evidence = [("result.sources", src, [src]) for src in SRC]
        return self.envelope(result, boundary, evidence, limit, more, cursor)

    def envelope(self, result, boundary, evidence=(), limit=20, more=False, cursor=None):
        used = list(dict.fromkeys(src for _, src, _ in evidence))
        return {"schema_version": "obi-mcp/0.1", "dataset": self.dataset, "result": result,
                "platform_status_boundary": {"code": boundary, "statement_zh": BOUNDARIES[boundary],
                    "is_scholarly_consensus": False, "must_not_claim": ["将平台状态作为学术定论"]},
                "provenance": [{"field": field, "source_id": src, "record_ids": ids,
                    "upstream_version": self.sources[src]["version"], "license": self.sources[src]["spdx_id"]}
                    for field, src, ids in evidence],
                "license": {"spdx": list(dict.fromkeys(self.sources[s]["spdx_id"] for s in SRC)), "attribution_required": True},
                "citation_text": "\n".join(self.sources[s]["attribution_text"] for s in used),
                "limits": {"page_size": limit, "truncated": more, "next_cursor": cursor}}


class RPCError(Exception):
    def __init__(self, code, message):
        self.code, self.message = code, message


def _package_version():
    try:
        return importlib_metadata.version("obi-open-mcp")
    except Exception:
        return "0.1.0"


class Session:
    def __init__(self, service):
        self.service, self.state = service, "new"
        self.version = None

    def dispatch(self, method, p):
        if method == "ping":
            return {}
        if method == "initialize":
            client = p.get("clientInfo")
            if (self.state != "new" or not isinstance(p.get("protocolVersion"), str)
                    or not isinstance(p.get("capabilities"), dict) or not isinstance(client, dict)
                    or not all(isinstance(client.get(k),str) for k in ("name","version"))):
                raise RPCError(-32602, "初始化参数或状态无效。")
            self.state = "initializing"
            version = p["protocolVersion"]
            self.version = version if version in VERSIONS else VERSIONS[0]
            return {"protocolVersion": self.version,
                    "serverInfo": {"name": "obi-open-mcp", "version": _package_version()},
                    "capabilities": {"tools": {}, "resources": {}}}
        if self.state != "ready":
            raise RPCError(-32001, "请先完成初始化。")
        if method == "tools/list":
            return {"tools": TOOLS}
        if method == "resources/list":
            return {"resources": [RIGHTS_RESOURCE]}
        if method == "resources/read":
            if p.get("uri") != RESOURCE:
                raise RPCError(-32002, "资源不存在。")
            return {"contents": [{"uri": RESOURCE, "mimeType": "application/json",
                                  "text": compact(self.service.call("sources_and_rights", {}))}]}
        if method == "tools/call":
            name = p.get("name")
            if not isinstance(name, str) or name not in SPECS:
                raise RPCError(-32602, "工具未登记。")
            raw_args = p.get("arguments")
            args = {} if raw_args is None else raw_args
            if not isinstance(args, dict):
                raise RPCError(-32602, "arguments 须为对象。")
            try:
                payload = self.service.call(name, args)
            except (ValueError, KeyError, TypeError, AttributeError) as exc:
                payload = self.service.envelope({"error":{"code":"INVALID_ARGUMENTS","message":str(exc) or "参数类型或必填字段无效。"}}, "NOT_APPLICABLE")
            return {"isError": "error" in payload["result"], "structuredContent": payload,
                    "content": [{"type":"text", "text":compact(payload)}]}
        raise RPCError(-32601, "方法未登记。")

    def receive(self, line):
        try:
            req = json.loads(line)
        except (ValueError, UnicodeError, RecursionError):
            return {"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":"JSON 解析失败。"}}
        # 2025-03-26 的 stdio 客户端可以批量发送请求；后续协议已移除批次。
        if isinstance(req,list) and req and self.version=="2025-03-26" and self.state=="ready":
            return [r for entry in req if (r := self.handle(entry)) is not None] or None
        return self.handle(req)

    def handle(self, req):
        rid = None
        try:
            if not isinstance(req, dict) or req.get("jsonrpc") != "2.0" or not isinstance(req.get("method"), str):
                raise RPCError(-32600, "请求格式无效。")
            if "id" not in req:
                if req["method"] == "notifications/initialized" and self.state == "initializing":
                    self.state = "ready"
                return None
            if type(req["id"]) not in (int, str):
                raise RPCError(-32600, "请求编号无效。")
            rid = req["id"]
            params = req.get("params", {})
            if not isinstance(params, dict):
                raise RPCError(-32602, "参数须为对象。")
            return {"jsonrpc": "2.0", "id": rid, "result": self.dispatch(req["method"], params)}
        except RPCError as exc:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": exc.code, "message": exc.message}}
        except (KeyError, TypeError, AttributeError):
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": "参数类型或必填字段无效。"}}
        except (sqlite3.Error, OverflowError):
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32603, "message": "清洁库查询失败。"}}
        except Exception:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32603, "message": "内部错误。"}}


def start_stdio(path, expected_sha256=None):
    try:
        service = PublicService(path,expected_sha256)
    except (OSError, KeyError, sqlite3.Error, ValueError):
        sys.exit("无法打开经清单与指纹验证的公开清洁库。")
    try:
        session = Session(service)
        for line in sys.stdin.buffer:
            reply = session.receive(line)
            if reply is not None:
                try:
                    sys.stdout.buffer.write((compact(reply)+"\n").encode("utf-8"))
                    sys.stdout.buffer.flush()
                except BrokenPipeError:
                    break
    finally:
        service.db.close()
