"""核对一份公开证据卡，或从 JSON 重新排印 Markdown。"""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys

try:
    from obi_open_mcp import server as public
except ModuleNotFoundError as exc:
    if exc.name != "obi_open_mcp":
        raise
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    from obi_open_mcp import server as public

DIGEST = '9fa1685fea6884af2be78fe6bf005ab36040dd5aad211bf672694d4ffb294c43'
SHOWCASE = ('OBIMD_M:ftj0qy2f7b', 'OBIMD_M:hftl4m18q0', 'OBIMD_M:5i4ba39u9k')
LINKS = {'复旦四方会同': 'https://fdgwz.org.cn/ZhuLuLab/Home', '殷契文渊': 'http://jgw.aynu.edu.cn/', '中研院小学堂': 'https://xiaoxue.iis.sinica.edu.tw/jiaguwen/'}
REVIEW = '本卡片仅汇总公开可复现的结构化证据，不含任何释读结论；学术判断、考释结论与对应署名归审阅学者，本项目仅署数据与工具支持；建议先记录是否已知该字既有学界定论，再保留全部反例与分歧'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def collect_annotations(db, cid):
    clauses = "SELECT DISTINCT sentence_id FROM occurrences WHERE char_id=?"
    periods = {}
    for r in db.execute("""SELECT seobi_period_class,period_major_group,sentence_id,piece_id,count(*) AS n
            FROM public_positions WHERE char_id=? AND group_type='卜辞句'
            GROUP BY sentence_id ORDER BY seobi_period_class,period_major_group,sentence_id""", (cid,)):
        key = (r[0], r[1])
        group = periods.setdefault(key, dict(period_class=r[0], major_group=r[1], occurrences=0,
                                             piece_ids=set(), sentence_ids=[]))
        group["occurrences"] += r["n"]
        group["piece_ids"].add(r["piece_id"])
        group["sentence_ids"].append(r["sentence_id"])
    for group in periods.values():
        group["pieces"] = len(group.pop("piece_ids"))

    def grouped(table, fields):
        bucket = {}
        columns = ",".join(fields)
        for r in db.execute(f"SELECT {columns},sentence_id,count(*) FROM {table} "
                            f"WHERE sentence_id IN ({clauses}) GROUP BY {columns},sentence_id ORDER BY {columns},sentence_id", (cid,)):
            key = tuple(r[f] for f in fields)
            g = bucket.setdefault(key, {**dict(zip(fields, key)), "records": 0, "sentence_ids": []})
            g["records"] += r[-1]
            g["sentence_ids"].append(r["sentence_id"])
        return list(bucket.values())

    return {"note": "仅正向主题标注，未标不能视为无关。实体含规则自动抽取项，rule_hit 与 confidence 沿用上游。",
            "periods": list(periods.values()), "themes": grouped("sentence_themes", ("theme",)),
            "entities": grouped("entity_mentions", ("canonical_name", "entity_type", "entity_role", "rule_hit", "confidence"))}


def parallel_witnesses(db, cid, blocked):
    groups = {kind: {"records": []} for kind in ("A1", "A2", "A3", "B")}
    native = cid.split(":")[1]
    def endpoint(sid):
        row = db.execute("""SELECT sentence_id,piece_id,obimd_text_ref,seobi_sentence_simple
                            FROM sentences WHERE sentence_id=?""", (sid,)).fetchone()
        # Use the other upstream transcription verbatim when a sentence contains an opaque
        # code for a different head. This choice is reproducible without a private lookup.
        codes = re.findall(r"\[([a-zA-Z0-9]{10})\]", row["obimd_text_ref"])
        fields = ("seobi_sentence_simple", "obimd_text_ref") if any(c != native for c in codes) else ("obimd_text_ref", "seobi_sentence_simple")
        for field in fields:
            if row[field] and (blocked is None or not blocked.search(row[field])):
                return {"sentence_id": sid, "piece_id": row["piece_id"], field: row[field]}
        return None

    def add(kind, key, pair_id, lsid, rsid, edits, rule):
        sides = [endpoint(sid) for sid in (lsid, rsid)]
        group = groups[kind]
        if None in sides:
            return
        group["records"].append({key: pair_id, "rule_version": rule, "left": sides[0], "right": sides[1], "edits": edits})

    for p in db.execute("""SELECT aid,kind,lsid,rsid,rule_version FROM parallel_a_pairs
            WHERE lsid IN (SELECT sentence_id FROM occurrences WHERE char_id=:cid)
               OR rsid IN (SELECT sentence_id FROM occurrences WHERE char_id=:cid)
            ORDER BY aid""", {"cid": cid}):
        edits = public.rows(db, """SELECT step,left_occ_id,right_occ_id,
            CASE WHEN ? IN (left_char_id,right_char_id) THEN 1 ELSE 0 END AS target_in_edit
            FROM parallel_a_edits WHERE aid=? ORDER BY step""", (cid, p["aid"]))
        add(p["kind"], "aid", p["aid"], p["lsid"], p["rsid"], edits, p["rule_version"])
    for r in db.execute("""SELECT b.bid,b.slot,b.rule_version,w.lsid,w.rsid,w.left_occ_id,w.right_occ_id
            FROM parallel_b_pairs b JOIN parallel_b_witnesses w USING(bid)
            WHERE :cid IN (b.left_char_id,b.right_char_id) ORDER BY b.bid,w.witness_ord""", {"cid": cid}):
        edits = [dict(step=r["slot"], left_occ_id=r["left_occ_id"], right_occ_id=r["right_occ_id"], target_in_edit=1)]
        add("B", "bid", r["bid"], r["lsid"], r["rsid"], edits, r["rule_version"])
    return groups


def evidence_card(db, cid, blocked, public_peers=None):
    require((blocked is None) != (public_peers is None), "须指定导出排除集或已公开的展示范围")
    require(public.HEAD.fullmatch(cid) and (not blocked or not blocked.search(cid)), "所选字头不在本次公开范围")
    head = public.character(db, cid)
    counts = head["counts"]
    counts["distinct_normalized_texts"] = db.execute("""SELECT count(DISTINCT same_text_group_id) FROM public_positions
        WHERE char_id=? AND group_type='卜辞句'""", (cid,)).fetchone()[0]
    fields = ("missing_slot_count", "unlabeled_box_count", "damaged_mark_count", "disputed_mark_count", "mismatch_mark_count")
    marks = db.execute("SELECT " + ",".join(f"coalesce(sum({f}),0)" for f in fields) +
                       " FROM sentences WHERE group_type='卜辞句' AND sentence_id IN "
                       "(SELECT sentence_id FROM occurrences WHERE char_id=?)", (cid,)).fetchone()
    own = dict(db.execute("SELECT mark_flag,count(*) FROM occurrences WHERE char_id=? GROUP BY mark_flag", (cid,)))
    coverage = db.execute("""SELECT (SELECT count(*) FROM pieces),
        (SELECT count(*) FROM sentences WHERE group_type='卜辞句'),(SELECT count(*) FROM characters WHERE on_piece_flag=1)""").fetchone()
    header = {"build_id": DIGEST[:12], "char_id": cid, "native_code": head["native_code"], "boundary_code": head["boundary_code"],
              "platform_reference": head["platform_reference_char"] if head["boundary_code"] == "PLATFORM_REF_STANDARD_HAN" else None,
              "boundary_statement": public.BOUNDARIES[head["boundary_code"]],
              "coverage": dict(zip(("pieces", "inscription_sentences", "attested_heads"), coverage)),
              "counts": counts, "sentence_marks": dict(zip(fields, marks)), "target_marks": {str(k): own.get(k, 0) for k in range(-1, 4)},
              "sources": public.rows(db, "SELECT source_id,version,attribution_text FROM sources WHERE source_id IN ('OBIMD','SEOBI') ORDER BY source_id")}
    groups, truncated = public.collocates(db, cid, db.execute("SELECT count(*) FROM characters").fetchone()[0])
    require(not truncated, "结构搭配读取不完整")
    safe_groups = {}
    for kind, items in groups.items():
        retained = []
        for row in sorted(items, key=lambda record: record["char_id"]):
            if ((blocked and blocked.search(public.compact(row))) or
                    (public_peers is not None and row["char_id"] not in public_peers[kind])):
                continue
            # Neighbour IDs identify observed positions. Only the target header carries a reference reading.
            retained.append({k: v for k, v in row.items() if k != "platform_reference_char"})
        safe_groups[kind] = retained
    pieces = public.rows(db, """SELECT piece_id,catalog_number FROM pieces WHERE piece_id IN
                (SELECT piece_id FROM occurrences WHERE char_id=?) ORDER BY catalog_series DESC,catalog_number""", (cid,))
    for piece in pieces:
        piece["catalog"] = public.catalog_ref(piece["piece_id"])
    return {"header": header, "glyphs": [{f: g[f] for f in ("sub_char_code", "rel_image_path", "image_sha256")}
                                         for g in head["glyphs"]],
            "annotations": collect_annotations(db, cid), "parallels": parallel_witnesses(db, cid, blocked),
            "context": {**safe_groups, "catalog": pieces, "verification_links": LINKS,
                        "verification_note": "著录号按上游片号前缀推断。原拓片请回权威平台核验。"},
            "review": {"statement": REVIEW, "fields": dict.fromkeys(("审阅学者与署名", "审阅日期", "是否已知既有学界定论",
                                            "独立观察及依据", "反例与对应句号或字位号", "分歧及各方署名", "待核问题"), "")}}


def markdown(card):
    h, a, ctx = card["header"], card["annotations"], card["context"]
    name = h["platform_reference"] or h["native_code"]
    c, cov = h["counts"], h["coverage"]
    lines = [f"# {name} · 辞例证据卡", "", "## 一、字头与覆盖范围", "",
             f"构建 `{h['build_id']}` · 字头 `{h['char_id']}` · 平台状态 `{h['boundary_code']}`。{h['boundary_statement']}", "",
             f"公开子集收录 {cov['pieces']:,} 片、{cov['inscription_sentences']:,} 条卜辞句，其中 {cov['attested_heads']:,} 个主字头在本子集片上有出现记录。", "",
             f"本字出现 {c['occurrences']:,} 次，见于 {c['pieces']:,} 片、{c['sentence_groups']:,} 个句组。其中卜辞 {c['inscription_sentences']:,} 句，"
             f"不同规范化释文 {c['distinct_normalized_texts']:,} 条，严格完整 {c['strict_sentences']:,} 句，宽松完整 {c['relaxed_sentences']:,} 句。",
             "不同释文按卜辞去空白并作 Unicode NFC 规范化后去重。严格、宽松计数采用清洁库的目标字位条件，按句号去重。", ""]
    marks = h["sentence_marks"]
    labels = {"missing_slot_count":"残缺占位", "unlabeled_box_count":"无标签框", "damaged_mark_count":"残损标记",
              "disputed_mark_count":"争议标记", "mismatch_mark_count":"拓摹存疑标记"}
    lines.append("含目标的卜辞句去重后累计：" + "，".join(f"{label} {marks[k]}" for k, label in labels.items()) + "。")
    lines.append("目标字位的上游标记：" + "，".join(f"{s} {h['target_marks'][str(i)]}" for i, s in
                 enumerate(("普通", "残损", "归类争议", "仅拓片存疑", "仅摹本存疑"), -1)) + "。")
    lines.extend(["", *[f"- {s['source_id']}（{s['version']}）。{s['attribution_text']}" for s in h["sources"]],
                  "", "## 二、标准子字形", "", "图像路径相对于静态站根目录。", ""])
    for g in card["glyphs"]:
        lines.append(f"- `{g['sub_char_code']}` · `{g['rel_image_path']}` · SHA-256 `{g['image_sha256']}`")
    if not card["glyphs"]:
        lines.append("本版没有该字的标准代表图。")
    lines.extend(["", "## 三、分期类组与句级标注", "", a["note"]])
    for name, title in (("periods", "分期类组"), ("themes", "SEOBI 主题"), ("entities", "SEOBI 实体")):
        lines.extend(["", f"### {title}", ""])
        for row in a[name]:
            if name == "periods":
                label = f"{row['period_class'] or '未标类组'} / {row['major_group'] or '未标大组'}，{row['occurrences']} 字位，{row['pieces']} 片"
            elif name == "themes":
                label = f"{row['theme']}，{row['records']} 条标注"
            else:
                label = (f"{row['canonical_name']} · {row['entity_type']} / {row['entity_role']}，{row['records']} 次提及，"
                         f"rule_hit={row['rule_hit']}，confidence={row['confidence']}")
            lines.extend([f"<details><summary>{label} · {len(row['sentence_ids'])} 句</summary>", "",
                          "、".join(row["sentence_ids"]), "", "</details>", ""])
        if not a[name]:
            lines.append("本版无对应标注。")
    lines.extend(["", "## 四、同版平行辞例与跨片单槽骨架", "",
                  "A 收录含目标字的句对，B 收录目标字所在差异槽的已存跨片见证。空位表示该侧没有对应字位。"
                  "逐句标明原释文来源。OBIMD 原文含其他字头的编号占位时，优先列 SEOBI 的原始简释文。"])
    for kind, group in card["parallels"].items():
        lines.extend(["", f"### {kind}", ""])
        for pair in group["records"]:
            key = "bid" if kind == "B" else "aid"
            lines.append(f"- {key}={pair[key]}（{pair['rule_version']}）")
            for side, label in (("left", "左"), ("right", "右")):
                s = pair[side]
                source, text = ("OBIMD", s["obimd_text_ref"]) if "obimd_text_ref" in s else ("SEOBI", s["seobi_sentence_simple"])
                lines.append(f"  - {label} · {s['piece_id']} · {s['sentence_id']} · {source} · {text}")
            for edit in pair["edits"]:
                ids = ["空位" if edit[k] is None else f"occ_id={edit[k]}" for k in ("left_occ_id", "right_occ_id")]
                target = " · 涉及目标字" if edit["target_in_edit"] else ""
                lines.append(f"  - 差异 {edit['step']} · 左 {ids[0]} / 右 {ids[1]}{target}")
        if not group["records"]:
            lines.append("按本版规则未检出")
    lines.extend(["", "## 五、同位置替用字、左右紧邻与著录", "",
                  "同位置指两侧紧邻条件相同。每个字头列一个可回查的语境，频次来自全库同条件记录。各组按字头编号排列，仅列本版公开范围的同条件记录。"])
    slot_labels = {"<PLACEHOLDER>": "［缺位］", "<BOS>": "［句首］", "<EOS>": "［句尾］", "<UNLABELED>": "［无标框］"}
    def fmt_slot(v):
        return slot_labels.get(v, f"`{v}`")
    for kind, title in (("same_slot", "同位置替用字"), ("left", "左紧邻"), ("right", "右紧邻")):
        lines.extend(["", f"### {title}", ""])
        for r in ctx[kind]:
            scope = (f" · {r['shared_slots']} 种位置 · {fmt_slot(r['prev_char_id'])} / {fmt_slot(r['next_char_id'])}" if kind == "same_slot" else "")
            if kind == "same_slot" or r["example_sentence_id"] != r["target_sentence_id"]:
                loc_str = f" · 目标句 {r['target_sentence_id']} · 对照句 {r['example_sentence_id']}"
            else:
                loc_str = f" · 例句 {r['target_sentence_id']}"
            lines.append(f"- `{r['char_id']}` · 出现 {r['occurrences']} 次{scope}{loc_str}")
        if not ctx[kind]:
            lines.append("按本版规则未检出")
    lines.extend(["", "### 著录片号与核验入口", "", ctx["verification_note"], ""])
    for series in ("《合集》", "《花东》"):
        labels = [f"{r['piece_id']}（{r['catalog_number']}）" for r in ctx["catalog"] if r["catalog"].startswith(series)]
        lines.extend([f"<details><summary>{series} · {len(labels)} 片</summary>", "",
                      "、".join(labels) if labels else "无对应片号。", "", "</details>", ""])
    lines += [f"- [{name}]({url})" for name, url in ctx["verification_links"].items()]
    lines.extend(["", "## 六、合作学者审阅与分歧记录", "", card["review"]["statement"] + "。", ""])
    lines += [f"- {field}：{value}" for field, value in card["review"]["fields"].items()]
    return "\n".join(lines).rstrip() + "\n"


def verify_references(db, card, md):
    """Check every published locator and both endpoints of every displayed edit."""
    pieces = {r[0] for r in db.execute("SELECT piece_id FROM pieces")}
    sentences = {r[0]: (r[1], r[2], r[3]) for r in db.execute("SELECT sentence_id,piece_id,obimd_text_ref,seobi_sentence_simple FROM sentences")}
    positions = {r[0]: (r[1], r[2]) for r in db.execute("SELECT occ_id,sentence_id,char_id FROM occurrences")}
    expected = {"piece": set(), "sentence": set(), "occ": set()}
    def walk(obj):
        if isinstance(obj, list):
            for item in obj:
                walk(item)
        if not isinstance(obj, dict):
            return
        for key, val in obj.items():
            if key.endswith("sentence_id") or key == "sentence_ids":
                values = val if isinstance(val, list) else [val]
                expected["sentence"].update(values)
            elif key == "piece_id":
                expected["piece"].add(val)
            elif key.endswith("occ_id") and val is not None:
                expected["occ"].add(val)
            elif isinstance(val, (list, dict)):
                walk(val)
    walk(card)
    for group in card["parallels"].values():
        for pair in group["records"]:
            for side in ("left", "right"):
                s = pair[side]
                original = sentences.get(s["sentence_id"])
                field, index = ("obimd_text_ref", 1) if "obimd_text_ref" in s else ("seobi_sentence_simple", 2)
                if original is None or original[0] != s["piece_id"] or original[index] != s[field]:
                    raise ValueError("句号、片号与原释文不符")
                for e in pair["edits"]:
                    oid = e[side + "_occ_id"]
                    if oid is not None and (oid not in positions or positions[oid][0] != s["sentence_id"]):
                        raise ValueError("差异字位与句号不符")
            for edit in pair["edits"]:
                target = any(positions[oid][1] == card["header"]["char_id"] for oid in
                             (edit["left_occ_id"], edit["right_occ_id"]) if oid is not None)
                if bool(edit["target_in_edit"]) != target:
                    raise ValueError("目标字与差异字位不符")
    glyphs = list(db.execute("SELECT sub_char_code,rel_image_path,image_sha256 FROM glyphs_std WHERE char_id=? ORDER BY sub_char_code",
                             (card["header"]["char_id"],)))
    if [tuple(g) for g in glyphs] != [(g["sub_char_code"], g["rel_image_path"], g["image_sha256"]) for g in card["glyphs"]]:
        raise ValueError("标准子字图未与数据库对齐")
    md_sids = set(re.findall(r"(?<![A-Za-z0-9])HD?[0-9]+#[0-9]+", md))
    md_pids = set(re.findall(r"(?<![A-Za-z0-9])HD?[0-9]+(?![A-Za-z0-9])", md))
    md_occ = {int(n) for n in re.findall(r"occ_id=(\d+)", md)}
    if (md != markdown(card) or not expected["piece"] <= pieces or not md_pids <= pieces
            or md_sids != expected["sentence"] or not md_sids <= sentences.keys()
            or md_occ != expected["occ"] or not md_occ <= positions.keys() or not expected["piece"] <= md_pids):
        raise ValueError("卡片文本或定位号不可回查")
    return len(md_pids), len(md_sids), len(md_occ)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("card", type=Path)
    p.add_argument("--db", type=Path, default=Path("release_assets/obi_public_clean.sqlite"))
    output = p.add_mutually_exclusive_group()
    output.add_argument("--render", action="store_true", help="写出由公开记录重建的 Markdown")
    output.add_argument("--json", action="store_true", help="写出由公开记录重建的 JSON")
    args = p.parse_args()
    card = json.loads(args.card.read_bytes())
    path = args.db.resolve(strict=True)
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(1024*1024), b""):
            digest.update(block)
    if digest.hexdigest() != DIGEST or card["header"]["build_id"] != digest.hexdigest()[:12]:
        sys.exit("构建指纹不符。")
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        if db.execute("PRAGMA application_id").fetchone()[0] != 0x4F424931:
            sys.exit("数据库格式不符。")
        cid = card["header"]["char_id"]
        require(cid in SHOWCASE, "请选择本版三份公开样板之一。")
        peers = {k: {r["char_id"] for r in card["context"][k]} for k in ("same_slot", "left", "right")}
        rebuilt = evidence_card(db, cid, None, public_peers=peers)
        require(rebuilt == card, "卡片与清洁库重建结果不一致。")
        md = markdown(rebuilt) if args.render or args.json else args.card.with_suffix(".md").read_text(encoding="utf-8")
        counts = verify_references(db, rebuilt, md)
    if args.render:
        sys.stdout.write(md)
    elif args.json:
        print(json.dumps(rebuilt, ensure_ascii=False, indent=2, allow_nan=False))
    else:
        print("PASS pieces=%s sentences=%s positions=%s" % counts)


if __name__ == "__main__":
    main()
