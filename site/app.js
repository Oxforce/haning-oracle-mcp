'use strict';
const $ = id => document.getElementById(id);
const chunks = new Map(), pending = new Map();
let catalog, current = '', searchVersion = 0, plateVersion = 0;
const cn = n => Number(n).toLocaleString('zh-CN');
const nat = cid => cid && cid.replace(/^OBIMD_M:/,'');
const han = value => value && /^\p{Script=Han}$/u.test(value);
const label = id => { const v=catalog.heads[nat(id)]?.[0]; return han(v) ? v : nat(id); };
const titles = {PLATFORM_REF_STANDARD_HAN:'平台参考今字',PLATFORM_UNEXPLAINED:'平台标注未释',PLATFORM_REF_NONSTANDARD:'非标准参考值'};
function el(tag,cls='',text='') {
  const e=document.createElement(tag); if(cls) e.className=cls; if(text!=='') e.textContent=text; return e;
}
function button(text,fn,cls='chip') {
  const b=el('button',cls,text); b.type='button'; b.addEventListener('click',fn); return b;
}
function section(host,title) {
  const s=el('section'); s.append(el('h3','',title)); host.append(s); return s;
}
function jump(term) { $('query').value=term; run(term,true); }
function linkHead(id) { return button(label(id),()=>jump('OBIMD_M:'+nat(id)),'linkbtn'); }
function linkPiece(pid,focus=true) { return button(pid,()=>showPiece(pid,focus),'linkbtn'); }
function external(host,text,url) {
  const a=el('a','',text); a.href=url; a.target='_blank'; a.rel='noopener noreferrer'; host.append(a);
}
window.__OBI_LOAD_CHUNK__ = (key,data) => {
  chunks.set(key,data);
  if(key==='index') { catalog=data; start(); }
};
function load(key) {
  if(chunks.has(key)) return Promise.resolve(chunks.get(key));
  if(pending.has(key)) return pending.get(key);
  const p=new Promise((resolve,reject)=>{
    const tag=el('script'); tag.src='data/'+key+'.js';
    tag.onload=()=>{ pending.delete(key); chunks.has(key)?resolve(chunks.get(key)):reject(Error('分桶未登记'));tag.remove(); };
    tag.onerror=()=>{ pending.delete(key);tag.remove();reject(Error('分桶未能读取')); };
    document.head.append(tag);
  });
  pending.set(key,p); return p;
}
function start() {
  const q=$('quick'); q.append(button('演示：H11907 正反对贞候选（其雨 ↔ 不其雨）',()=>jump('H11907'),'demo'),el('span','','试查'));
  for(const t of ['王','日','月','雨','貞','婦','馬','車']) q.append(button(t,()=>jump(t)));
  q.append(button('平台未释字',()=>jump('OBIMD_M:'+catalog.unknown)),button('H2',()=>jump('H2')));
  $('credits').replaceChildren(...catalog.sources.map(s=>el('p','note',s.attribution_text)));
  $('config').textContent=JSON.stringify({mcpServers:{'obi-open-mcp':{command:'obi-open-mcp',args:['--db','<数据目录>/obi_public_clean.sqlite']}}},null,2);
  $('copy').onclick=async()=>{
    const text=catalog.sources.map(s=>s.attribution_text).join('\n');
    try {
      if(!navigator.clipboard) throw Error();
      await navigator.clipboard.writeText(text); $('copied').textContent='署名已复制';
    } catch {
      const area=el('textarea'); area.value=text; $('credits').append(area); area.select();
      const ok=document.execCommand('copy'); if(ok) area.remove();
      $('copied').textContent=ok?'署名已复制':'已选中署名，可手动复制';
    }
  };
  $('form').onsubmit=e=>{e.preventDefault();run($('query').value,true);};
  run('王',false);
}
function state(host,title,text) {
  host.replaceChildren(el('h2','',title),el('p','empty',text));
}
async function run(raw,interactive) {
  const term=raw.trim(), version=++searchVersion; ++plateVersion;
  const status=$('status'), panel=$('facts');
  panel.removeAttribute('aria-busy'); $('plate').removeAttribute('aria-busy');
  current=''; $('results').classList.remove('piece-only');
  if(!term) {
    status.textContent='请输入单字、字头编号或片号。'; $('query').focus();
    state(panel,'单字事实卡','等待检索。'); state($('plate'),'坐标合成整片版式','输入片号或选择辞例中的片号。'); return;
  }
  if(/^HD?\d{1,8}$/i.test(term)) {
    $('results').classList.add('piece-only'); status.textContent='片号检索 · '+term.toUpperCase();
    return showPiece(term.toUpperCase(),false);
  }
  const native=nat(term), direct=Object.hasOwn(catalog.heads,native);
  const ids=direct?[native]:Object.hasOwn(catalog.aliases,term)?catalog.aliases[term]:[];
  if(!ids.length) {
    status.textContent='当前检索库未命中。未命中不代表未识或不存在。';
    state(panel,'未找到这个字头','可改查繁体字、十位原编号或片号。');
    state($('plate'),'坐标合成整片版式','可直接试查 H2 或 HD2。'); return;
  }
  const id=ids[0]; status.textContent='正在读取字头记录…'; panel.setAttribute('aria-busy','true');
  try {
    const key='chars/b'+String(catalog.heads[id][1]).padStart(2,'0');
    const card=(await load(key))[id]; if(version!==searchVersion) return;
    current=card.char_id; panel.replaceChildren(); renderCard(panel,card,ids);
    status.textContent='检索到 '+cn(ids.length)+' 个字头 · 当前 '+card.char_id;
    if(interactive && panel.getBoundingClientRect().top<0) panel.scrollIntoView({block:'start'});
    if(!interactive) $('query').value='王';
    if(card.examples.length) await showPiece(card.examples[0][0],false);
    else state($('plate'),'坐标合成整片版式','该字头暂无可展开的卜辞例句，可直接输入片号查版式。');
  } catch {
    if(version!==searchVersion) return;
    status.textContent='字头记录读取失败。请保留 data 目录后重试。'; state(panel,'读取失败','请检查本地资料包。');
  } finally { if(version===searchVersion) panel.removeAttribute('aria-busy'); }
}
function renderCard(host,c,ids) {
  const top=el('section'), head=el('div','headrow'), word=el('div');
  word.append(el('h2','bigword',han(c.platform_reference_char)?c.platform_reference_char:'字头'),el('span','id',c.char_id));
  const kind=c.boundary_code, badge=el('span','badge '+(kind==='PLATFORM_UNEXPLAINED'?'unexplained':kind==='PLATFORM_REF_NONSTANDARD'?'nonstandard':''),titles[kind]);
  head.append(word,badge);top.append(head,el('p','note',catalog.boundaries[kind]),el('span','id',kind));host.append(top);
  if(ids.length>1) {
    const row=el('div','taglist'); row.append(el('span','note','同一检索字还命中'));
    ids.slice(1).forEach(id=>row.append(button(id,()=>jump('OBIMD_M:'+id)))); top.append(row);
  }
  const ref=c.platform_reference_char;
  if(ref && !han(ref)) top.append(el('p','note','平台参考值 · '+[...ref].map(ch=>'U+'+ch.codePointAt(0).toString(16).toUpperCase()).join(' ')));
  top.append(el('p','note','平台转写 · '+(c.transcription.join('、')||'无记录')));
  const gs=el('div','glyphs');
  for(const g of c.glyphs) {
    const fig=el('figure'), img=el('img'); img.src=g.rel_image_path; img.alt='标准子字图 '+g.sub_char_code;
    fig.append(img,el('figcaption','',g.sub_char_code));gs.append(fig);
  }
  top.append(gs,el('p','note',c.glyphs.length?'标准子字图 · OBIMD / CC BY 4.0':'此字头暂无标准子字图。'));
  const metrics=el('div','metrics');
  for(const [k,t] of [['occurrences','出现次数'],['pieces','出现片数'],['strict_sentences','严格完整句'],['relaxed_sentences','宽松完整句']]) {
    const m=el('div','metric');m.append(el('strong','',cn(c.counts[k])),el('span','',t));metrics.append(m);
  }
  top.append(metrics);
  const ex=section(host,'卜辞例句'); renderExamples(ex,c.examples);
  const usage=section(host,'跨片同槽与主题分布');
  usage.append(el('p','','该字头占据差异槽的跨片模板共 '+cn(c.cross_piece_slots)+' 组。'));
  usage.append(el('p','note','按含此字头的不同卜辞句计，仅列正向标注。'));
  const ts=el('div','taglist');usage.append(ts);
  for(const [t,n] of Object.entries(c.theme_counts)) ts.append(el('span','tag',themeNames[t]+' '+cn(n)+' 句'));
  if(!ts.childElementCount) ts.append(el('span','note','当前字头未见正向主题标注。'));
  const periods=section(host,'SEOBI 分期类组');
  periods.append(el('p','note','按目标字在卜辞中的出现次数计。'));
  const bars=el('div','bars');periods.append(bars);
  let more;
  c.periods.forEach((p,i)=>{
    if(i===5){more=el('details');more.append(el('summary','','其余 '+(c.periods.length-5)+' 个类组'));periods.append(more);}
    const row=el('div','bar'), track=el('div','track'), fill=el('i');
    fill.style.width=(p.occurrences/c.periods[0].occurrences*100)+'%';track.append(fill);
    row.append(el('span','',p.seobi_period_class||'未标类组'),track,el('b','',cn(p.occurrences)));
    row.title=p.period_major_group||'未标大组';(i<5?bars:more).append(row);
  });
  if(!c.periods.length) periods.append(el('p','note','暂无分期记录。'));
  renderNeighbors(section(host,'同位置字与紧邻搭配'),c.neighbors);
  const dict=section(host,'《说文解字》');
  for(const r of c.dictionary) {
    const d=el('div','entry');d.append(el('h4','',r.wordhead+' · '+r.radical+'部'),
      el('p','',r.explanation),el('p','note','构件 · '+(r.components.join('、')||'无记录')+'　声符线索 · '+(r.phonetic_clue||'无记录')),
      el('span','id','条目 '+r.shuowen_id+' · 卷 '+r.volume));dict.append(d);
  }
  if(!c.dictionary.length) dict.append(el('p','note','参考字及转写未命中条目。'));
  dict.append(el('p','note','Shuowen.org · Apache-2.0。'+catalog.clue+'。'));
  const links=section(host,'外部资料库'), r=el('div','links');
  external(r,'小学堂 · 字形演变入口','https://xiaoxue.iis.sinica.edu.tw/');external(r,'殷契文渊 · 著录检索入口','http://jgw.aynu.edu.cn/');links.append(r);
}
function renderExamples(host,items) {
  if(!items.length){host.append(el('p','note','此字头暂无卜辞例句。'));return;}
  const list=el('div'), nav=el('div','row examples-nav'), pages=Math.ceil(items.length/5);
  let page=0;
  const stamp=el('span','note'), prev=button('上一页',()=>draw(page-1)), next=button('下一页',()=>draw(page+1));
  nav.append(prev,stamp,next);host.append(el('p','note','选择片号可展开整片版式。'),list,nav);
  function draw(n) {
    page=n;list.replaceChildren();let last='', group;
    for(const [pid,idx,period,strict,relaxed,text] of items.slice(n*5,n*5+5)) {
      if(last!==pid){group=el('div','example');group.append(linkPiece(pid));list.append(group);last=pid;}
      group.append(el('p','',text),el('span','note',pid+'#'+idx+' · '+(period||'未标类组')+' · '+(strict?'严格完整':relaxed?'宽松完整':'未达完整条件')));
    }
    stamp.textContent=(n+1)+' / '+cn(pages)+' 页 · 共 '+cn(items.length)+' 句';prev.disabled=n===0;next.disabled=n+1>=pages;
  }
  draw(0);
}
function renderNeighbors(host,groups) {
  const tabs=el('div','tabs'), body=el('div');host.append(tabs,body);
  const labels={same_slot:'相同前后字',left:'左邻字',right:'右邻字'};
  function draw(key) {
    body.replaceChildren();
    [...tabs.children].forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.key===key)));
    if(!groups[key]?.length){body.append(el('p','note','暂无可比字例。'));return;}
    const table=el('table'), th=el('tr');['参考字 / 编号','次数','目标字例句','对照字例句'].forEach(t=>th.append(el('th','',t)));table.append(th);
    for(const r of groups[key]) {
      const tr=el('tr'), td=el('td');td.append(linkHead(r.char_id));tr.append(td,el('td','',cn(r.occurrences)));
      for(const sid of [r.target_sentence_id,r.example_sentence_id]){
        const cell=el('td');cell.append(button(sid,()=>showPiece(sid.split('#')[0],true),'linkbtn'));tr.append(cell);
      }
      table.append(tr);
    }
    body.append(table);
  }
  for(const [k,t] of Object.entries(labels)){const b=button(t,()=>draw(k));b.dataset.key=k;tabs.append(b);}
  draw('same_slot');
}
const themeNames={ritual:'祭祀',rain:'雨',spatial:'空间',war:'战争',agriculture:'农业'};
const kindNames={A1:'规则识别的正反对贞候选',A2:'单槽替换',A3:'双槽或高重合'};
function renderEvidence(host,p,groups,pairs) {
  const title=p.piece_id.startsWith('HD')?'《花东》':'《合集》';
  const reference=title+p.catalog_number;
  const byId=new Map(groups.map(g=>[g[0],g]));
  const part=section(host,'同版平行辞例');
  if(!pairs.length) part.append(el('p','note','按本版规则，本片未检出同版句对。'));
  for(const [kind,left,right,edits] of pairs) {
    const card=el('div','comparison');
    const insertion=edits.some(([l,r,n])=>n && (l===null || r===null));
    card.append(el('h4','',kind+' · '+kindNames[kind]),el('p','note',insertion?'否定词增减':edits.some(e=>e[2])?'涉及否定字替换':'字位增减或替换'));
    const columns=el('div','paircols');card.append(columns);
    [left,right].forEach((sid,side)=>{
      const [, , ,pos,raw]=byId.get(sid);
      const changed=new Set(edits.map(e=>e[side]).filter(id=>id!==null));
      const cell=el('div'), line=el('p','reading'), tokens=raw.match(/\[[^\]]*\]|[^\[\]]/gu)||[];
      tokens.forEach((token,i)=>{
        const occ=pos[i][7];
        line.append(changed.has(occ)?el('mark','',token):document.createTextNode(token));
      });
      cell.append(el('span','id',sid),line,el('span','id',changed.size?'差异字位 occ_id '+[...changed].join('、'):'差异处为空位'));
      columns.append(cell);
    });
    part.append(card);
  }
  const ann=section(host,'SEOBI 句级标注');
  ann.append(el('p','note','仅正向主题标注，未标不能视为无关。实体含规则自动抽取项。'));
  for(const [sid,type,, ,raw,themes,mentions] of groups) {
    if(type!=='卜辞句')continue;
    const item=el('div','annline');item.append(el('span','id',sid),el('span','',raw));
    for(const t of themes)item.append(el('span','tag',themeNames[t]+' · '+t));
    if(!themes.length)item.append(el('span','note','本句无正向主题记录'));
    for(const [word,name,t,role,rule,confidence] of mentions)
      item.append(el('span','tag',word+' · '+name+' / '+t+' / '+role+' · '+rule+' / '+confidence));
    if(!mentions.length)item.append(el('span','note','本句无实体提及记录'));
    ann.append(item);
  }
  const verify=section(host,'著录与核验');
  verify.append(el('p','',reference+' · 系列按上游片号推断。原拓片请回权威平台核验。'));
  const links=el('div','links');
  external(links,'复旦 · 四方会同','https://fdgwz.org.cn/ZhuLuLab/Home');
  external(links,'殷契文渊','http://jgw.aynu.edu.cn/');
  external(links,'中研院 · 小学堂','https://xiaoxue.iis.sinica.edu.tw/jiaguwen/');verify.append(links);
  const sids=groups.map(g=>g[0]), ids=groups.flatMap(g=>g[3].map(o=>o[7]));
  const cite=['甲骨文辞例开放检索库','构建 '+catalog.build_id,reference,p.piece_id,...sids,'字位 '+ids.join(', ')].join(' · ')+
    '。\n'+[...catalog.sources.filter(s=>s.source_id!=='SHUOWEN').map(s=>s.attribution_text),catalog.coverage_note,'著录系列按片号前缀推断，请回原资料核验。'].join('\n');
  const state=el('span','note');state.setAttribute('role','status');
  const copy=button('复制本片带版本引文',async()=>{
    try {await navigator.clipboard.writeText(cite);state.textContent='引文已复制';}
    catch {const box=el('textarea','citation');box.readOnly=true;box.value=cite;box.setAttribute('aria-label','本片带版本引文');
      state.replaceChildren(document.createTextNode('已选中引文，可手动复制。'),box);box.select();
      try {if(document.execCommand('copy'))state.textContent='引文已复制';} catch {}}
  });verify.append(copy,state);
}
const svgNS='http://www.w3.org/2000/svg';
function svg(tag,attrs) {
  const node=document.createElementNS(svgNS,tag);
  for(const [key,val] of Object.entries(attrs)) node.setAttribute(key,val);
  return node;
}
async function showPiece(pid,focus) {
  const version=++plateVersion, host=$('plate');
  host.setAttribute('aria-busy','true');
  state(host,'坐标合成整片版式','正在读取 '+pid+' 的字位…');
  if(focus){host.focus({preventScroll:true});host.scrollIntoView({block:'start'});}
  try {
    const i=Number(pid.replace(/^HD?/,''))%catalog.piece_buckets, key='pieces/p'+String(i).padStart(3,'0');
    const entry=(await load(key))[pid];if(version!==plateVersion)return;
    if(!entry){state(host,'未收录片号 '+pid,'可试查 H2 或 HD2。未命中不代表该片不存在。');return;}
    const [p,groups,pairs]=entry;
    const head=el('div','panelhead');head.append(el('h2','','坐标合成整片版式'),el('span','folio',pid));
    host.replaceChildren(head,el('p','note',p.catalog_series.replace('H_','').replace('HD_','')+' · '+(Object.keys(p.seobi_period_class).join('、')||'未标类组')+' · '+groups.length+' 个句组'));
    if(!current)renderEvidence(host,p,groups,pairs);
    const sheet=svg('svg',{class:'sheet',role:'group','aria-label':pid+' 字位布局图'}); host.append(sheet);
    const points=groups.flatMap(g=>g[3]);
    if(points.length) {
      const x0=Math.min(...points.map(o=>o[3])),y0=Math.min(...points.map(o=>o[4]));
      const w=Math.max(...points.map(o=>o[3]+o[5]))-x0,h=Math.max(...points.map(o=>o[4]+o[6]))-y0;
      const pad=Math.max(w,h)*0.055+1;sheet.setAttribute('viewBox',[x0-pad,y0-pad,w+2*pad,h+2*pad].join(' '));
    }
    const colors=['#286250','#8d613b','#526a80','#70617b','#726f3b'];
    const readout=el('p','note','悬停或聚焦查看字序，点击有编号的字位可查字。');
    groups.forEach(([sid,type,period,positions],ix)=>{
      const color=colors[ix%colors.length];
      positions.forEach(([ord,id,sub,x,y,w,h])=>{
        const chosen=Boolean(id && current==='OBIMD_M:'+id);
        const title=sid+' · '+type+' · 字序 '+ord+' · '+(id?label(id)+' / '+id:'缺字位');
        const g=svg('g',id?{role:'button',tabindex:'0','aria-label':title}:{role:'img','aria-label':title});
        const t=svg('title',{});t.textContent=title;g.append(t);
        const outline={x,y,width:w,height:h,fill:chosen?'#e2ad8d':color,'fill-opacity':chosen?'.48':'.12',
          stroke:chosen?'#9e3524':color,'stroke-width':chosen?2.5:0.8,'vector-effect':'non-scaling-stroke'};
        if(!sub)outline['stroke-dasharray']='4 3';
        g.append(svg('rect',outline));
        if(sub) g.append(svg('image',{x:x+w*.08,y:y+h*.06,width:w*.84,height:h*.86,href:'glyphs_std/'+sub+'.png',preserveAspectRatio:'xMidYMid meet'}));
        else {const mark=svg('text',{x:x+w/2,y:y+h*.69,'text-anchor':'middle','font-size':Math.min(w,h)*.62,fill:color});mark.textContent='□';g.append(mark);}
        const size=Math.min(w*.22,h*.24);const seq=svg('text',{x:x+w*.03,y:y+h*.95,'font-size':size,fill:chosen?'#852914':color});
        seq.textContent=String(ord);g.append(seq);
        g.onpointerenter=g.onfocus=()=>{readout.textContent=title;};
        if(id){const go=()=>jump('OBIMD_M:'+id);g.onclick=go;g.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();go();}};}
        sheet.append(g);
      });
    });
    const legend=el('div','legend');
    if(current){const sw=el('span');sw.append(el('i','key'),document.createTextNode('当前检索字'));legend.append(sw);}
    legend.append(el('span','','底色区分句组'),el('span','','□ 缺标准图'));
    host.append(legend,readout,el('p','notice','本版式由 OBIMD（CC BY 4.0）标注坐标与标准子字形合成，仅作空间排布示意，非原片拓片、非原片摹本。'));
    const groupList=el('details');groupList.append(el('summary','','查看本片 '+groups.length+' 个句组'));
    for(const [sid,type,period,pos] of groups)groupList.append(el('p','note',sid+' · '+type+' · '+(period||'未标类组')+' · '+pos.length+' 个字位'));
    host.append(groupList);
    if(current)renderEvidence(host,p,groups,pairs);
  } catch {if(version===plateVersion)state(host,'版式读取失败','请检查 data/pieces 目录后重新选择片号。');}
  finally {if(version===plateVersion)host.removeAttribute('aria-busy');}
}
