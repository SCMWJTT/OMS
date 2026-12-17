/* Operating model projections. All labels and connections come from the semantic model. */
const ONEModelUI = (() => {
  const OM = window.ONEOperatingModel;
  let model;
  const get = () => model || (model = OM.build(D));
  const e = esc;
  const illustrations=window.ODNAIllustrations;
  const ill=illustrations.renderer(D.diagramTheme,{esc:e,href:id=>url(id),icon:ico,source:src=>sourceLink(src)});
  const url = id => "#/operating-model/" + encodeURIComponent(id);
  const node = id => get().nodes.get(id);
  const label = type => OM.TYPES[type] || type;
  const nfmt = n => n.toLocaleString();
  const attrs = id => 'href="' + e(url(id)) + '"';
  const idLabel = n => ["document","process","risk","control","role","duty","asset","sce","objective","kpi","event","action","change","improvement","opportunity"].includes(n.type) ? n.key : "";
  const chip = (id, name) => node(id) ? '<a class="om-chip" '+attrs(id)+'>'+e(name || node(id).label)+'</a>' : e(name || id);
  function sourceLink(src, text="Source") {
    if(!src) return "";
    if(src.kind==="document") {
      const h="#/doc/"+src.document+(src.section?"/"+encodeURIComponent(src.section):"");
      return '<a class="om-source" href="'+e(h)+'">'+e(text)+': '+e(src.document)+(src.revision?' · Rev '+e(src.revision):'')+(src.block!==undefined?' · block '+(src.block+1):'')+(src.row!==undefined?' · row '+src.row:'')+' ↗</a>';
    }
    if(src.kind==="process") return '<a class="om-source" href="#/process/'+e(src.process)+(src.step?'/'+e(src.step):'')+'">'+e(text)+': '+e(src.process)+(src.step?' / '+e(src.step):'')+(src.field==='flows'?' · transfer '+(src.index+1):'')+' ↗</a>';
    if(src.kind==="news") return '<a class="om-source" href="#/news/'+e(src.key)+'">'+e(text)+': news ↗</a>';
    return '<span class="om-source">'+e(text)+': '+e(src.register || "ONE protocol")+(src.key?' · '+e(src.key):'')+'</span>';
  }
  function sequence(seq, compact=false) {
    return '<div class="om-sequence" aria-label="Numbered procedure steps">'+seq.items.map(s=>'<div class="om-step"><span class="om-step-no">'+s.number+'</span><div><a '+attrs(s.id)+' class="om-step-text">'+e(s.text)+'</a>'+(s.actor?'<div class="om-actor">Named actor: '+chip(s.actor)+'</div>':'')+(compact?'':sourceLink(s.source))+'</div></div>').join("")+'</div>';
  }
  function responsibilityTable(t) {
    // A table remains an unordered collection. Do not imply sequencing or RACI.
    return '<div class="om-table-scroll"><table class="om-table"><thead><tr>'+t.headers.map(h=>'<th scope="col">'+e(h)+'</th>').join("")+'</tr></thead><tbody>'+t.rows.map(r=>'<tr>'+t.headers.map((_,i)=>'<td>'+(i===t.roleCol&&r.actor?chip(r.actor,r.cells[i]):i===t.workCol?'<a '+attrs(r.id)+'>'+e(r.cells[i])+'</a>':e(r.cells[i]||""))+'</td>').join("")+'</tr>').join("")+'</tbody></table></div>';
  }
  function documentHeader(doc) {
    const v=get().views.get(doc.id); if(!v) return "";
    const m=get(), counts=[["Numbered sequences",v.sequences.length],["Activity / role tables",v.tables.length],["Styled statements",v.statements.length],["Linked process models",v.processes.length]];
    return '<section class="om-doc-overview"><div class="om-header"><div><div class="om-kicker">OPERATING MODEL · DOCUMENT SOURCE</div><h2>Business activity in this document</h2><p>Generated from the issued document and its existing process links. The document remains authoritative.</p></div><a class="btn primary" '+attrs("document:"+doc.id)+'>Explore model →</a></div><div class="om-metrics">'+counts.map(([l,n])=>'<div><strong>'+nfmt(n)+'</strong><span>'+e(l)+'</span></div>').join("")+'</div>'+
      (v.sequences.length||v.tables.length?'<div class="om-jumps">'+[...v.sequences.map(v=>({section:v.section,title:v.title,kind:"Sequence"})),...v.tables.map(v=>({section:v.section,title:v.title,kind:"Role / activity table"}))].map(s=>s.section?'<a href="#/doc/'+e(doc.id)+'/'+e(s.section)+'">'+e(s.kind)+' · '+e(s.title)+' ↓</a>':'').join("")+'</div>':'')+
      (v.processes.length?'<div class="om-process-links"><span>Existing process definitions:</span> '+v.processes.map(id=>chip("process:"+id)).join(" ")+'</div>':'')+'</section>';
  }
  function sectionFigures(doc,s) {
    const v=get().views.get(doc.id); if(!v||!s.bm)return "";
    const sequences=v.sequences.filter(x=>x.section===s.bm), tables=v.tables.filter(x=>x.section===s.bm);
    if(!sequences.length&&!tables.length)return "";
    return '<details class="om-inline" open><summary>Generated business view <span>'+e(sequences.length?sequences.length+' numbered sequence'+(sequences.length===1?'':'s'):'')+(sequences.length&&tables.length?' · ':'')+e(tables.length?tables.length+' activity / role table'+(tables.length===1?'':'s'):'')+'</span></summary><div class="om-inline-inner">'+
      sequences.map(x=>'<div class="om-caption">Document numbering · local sequence only</div>'+sequence(x,true)).join("")+
      tables.map(x=>'<div class="om-caption">Explicit table columns · no inferred sequence</div>'+responsibilityTable(x)).join("")+
      '<p class="om-caption">Generated from the original blocks below. Select an activity or role to inspect its source.</p></div></details>';
  }
  function controlCard(c) {
    return '<a class="om-control" '+attrs(c.id)+'><div><b>'+ill.icon("control",24)+e(c.key)+'</b><span class="om-status">'+e(c.data.health||"Not stated")+'</span></div><span>'+e(c.label)+'</span><small>'+e(c.data.position||"Position not stated")+' · '+e(c.data.owner||"Owner not stated")+'</small></a>';
  }
  function riskDiagram(v) {
    const r=v.risk.data;
    return '<section class="om-panel"><div class="om-header"><div><h2>Risk pathways and controls</h2><p>From the risk and control registers. A control is allocated to a particular threat only when the recorded threat text matches exactly.</p></div><a class="btn small" href="#/risk/'+e(v.risk.key)+'">Risk register →</a></div><div class="om-bowtie"><div class="om-bow-col"><h3>Threats &amp; allocated controls</h3>'+ (v.threats.length?v.threats.map(t=>'<div class="om-threat"><b>'+e(t.text)+'</b>'+ (t.controls.length?t.controls.map(controlCard).join(""):'<small>No exact control-to-threat match in the register</small>')+'</div>').join(""):'<p class="muted">No threats listed.</p>')+'</div><div class="om-risk-center"><div class="om-risk-hazard"><small>HAZARD</small><strong>'+e(r.hazard||"Not stated")+'</strong></div><div class="om-risk-event"><small>TOP EVENT</small><strong>'+e(r.top_event||v.risk.label)+'</strong></div><div class="om-risk-rating"><span>Current</span><b>'+e(r.current_rating||"Not stated")+'</b><span>Residual</span><b>'+e(r.residual_rating||"Not stated")+'</b></div></div><div class="om-bow-col"><h3>Consequences</h3>'+(v.consequences.length?v.consequences.map(c=>'<div class="om-consequence">'+e(c)+'</div>').join(""):'<p class="muted">No consequences listed.</p>')+'</div></div>'+
      '<div class="om-pool"><h3>Risk-level controls without an exact threat allocation ('+v.unallocated.length+')</h3><p class="om-caption">These are associated with the risk, not evidence of a specific threat or consequence pathway. Recorded health is not independently verified.</p><div class="om-controls-grid">'+v.unallocated.map(controlCard).join("")+'</div></div></section>';
  }
  function processProjection(n) {
    const p=n.data;
    return '<section class="om-panel"><div class="om-header"><div><h2>Existing process definition</h2><p>'+e(p.summary||"")+'</p></div><a class="btn small primary" href="#/process/'+e(p.id)+'">Open process map →</a></div>'+
      (p.stages?.length?'<div class="om-stages">'+p.stages.map(s=>'<div class="om-stage"><h3>'+ico(s.icon||'mo.process',24,{tip:false})+e(s.name)+'</h3><p>'+e(s.summary||"")+'</p><div>'+s.steps.map(id=>{const st=node("step:"+p.id+"/"+id);return st?'<a '+attrs(st.id)+'><b>'+e(id)+'</b> '+e(st.label)+'</a>':""}).join("")+'</div></div>').join("")+'</div>':'')+
      '<div class="om-caption">Stages are grouped as defined in the process file. Branches, loops and decisions are represented in the original process map and step relationships.</div></section>'+ill.transferPanel(illustrations.transferView(get(),p.id));
  }
  function statementGroups(v) {
    const m=get(), groups=new Map();
    for(const id of v.statements) {
      const n=m.nodes.get(id); if(!groups.has(n.type))groups.set(n.type,[]); groups.get(n.type).push(n);
    }
    return [...groups].filter(([type])=>type!=="activity").map(([type,items])=>'<details class="om-view"><summary>'+e(label(type))+' <small>'+items.length+' statements</small></summary><div class="om-statement-list">'+items.map(n=>{
      const outgoing=(m.adjacency.get(n.id)||[]).filter(e=>e.from===n.id);
      const actors=outgoing.filter(e=>e.relation==="named actor");
      const controls=outgoing.filter(e=>e.relation==="defines or cites control");
      return '<div class="om-rel-card"><a '+attrs(n.id)+'>'+e(n.label)+'</a>'+ (actors.length?'<div class="om-actor">Named actor: '+actors.map(x=>chip(x.to)).join(" ")+'</div>':"")+(controls.length?'<div class="om-actor">Register control: '+controls.map(x=>chip(x.to,node(x.to).key)).join(" ")+'</div>':"")+sourceLink(n.source)+'</div>';
    }).join("")+'</div></details>').join("");
  }
  function documentProjection(n) {
    const v=get().views.get(n.key);
    return '<section class="om-panel"><div class="om-header"><div><h2>Document-derived views</h2><p>'+v.statements.length+' styled statements · '+v.sequences.length+' numbered sequences · '+v.tables.length+' activity / role tables</p></div><a class="btn small primary" href="#/doc/'+e(n.key)+'">Read original document →</a></div>'+
      (v.sequences.length||v.tables.length? v.sequences.map(s=>'<details class="om-view" '+(s===v.sequences[0]?'open':'')+'><summary>'+e(s.title)+' <small>'+s.items.length+' steps</small></summary>'+sequence(s)+'</details>').join("")+v.tables.map(t=>'<details class="om-view" '+(!v.sequences.length&&t===v.tables[0]?'open':'')+'><summary>'+e(t.title)+' <small>'+t.rows.length+' rows</small></summary>'+responsibilityTable(t)+'</details>').join(""):'<p class="om-empty">No explicit numbered sequence or supported activity/role table was detected. This is not proof that the document lacks a process. Styled statements and process links remain available below.</p>')+
      '<h3 class="om-statement-heading">Styled statements and obligations</h3>'+statementGroups(v)+
      (v.processes.length?'<h3>Existing linked process definitions</h3><div class="om-jumps">'+v.processes.map(id=>chip("process:"+id)).join("")+'</div>':'')+'</section>';
  }
  function relationGroups(n,incoming) {
    const m=get(), groups=new Map();
    for(const edge of m.adjacency.get(n.id)||[]) {
      if((edge.to===n.id)!==incoming)continue;
      const peer=m.nodes.get(incoming?edge.from:edge.to);
      if(!peer)continue;
      const key=edge.relation+" · "+label(peer.type);
      if(!groups.has(key))groups.set(key,[]);
      groups.get(key).push({peer,edge});
    }
    return [...groups.entries()].sort((a,b)=>a[0].localeCompare(b[0]));
  }
  function relationCards(groups) {
    if(!groups.length)return '<p class="om-empty">No recorded relationships in this direction.</p>';
    return groups.map(([name,list])=>'<details class="om-rel-group" open><summary>'+e(name)+' <b>'+list.length+'</b></summary><div class="om-rel-list">'+list.slice(0,6).map(({peer,edge})=>'<div class="om-rel-card"><a '+attrs(peer.id)+'>'+ (idLabel(peer)?'<small>'+e(idLabel(peer))+'</small>':'')+e(peer.label)+'</a>'+(edge.detail?'<span>'+e(edge.detail)+'</span>':'')+sourceLink(edge.source,"Evidence")+'</div>').join("")+(list.length>6?'<details class="om-more"><summary>Show '+(list.length-6)+' more</summary>'+list.slice(6).map(({peer,edge})=>'<div class="om-rel-card"><a '+attrs(peer.id)+'>'+e(peer.label)+'</a>'+(edge.detail?'<span>'+e(edge.detail)+'</span>':'')+sourceLink(edge.source,"Evidence")+'</div>').join("")+'</details>':'')+'</div></details>').join("");
  }
  function nativeLink(n) {
    const type=n.type, routeName={risk:"risk",control:"control",role:"role",duty:"duty",person:"person",site:"site",process:"process",step:"process",kpi:"kpi",improvement:"ci",news:"news"}[type];
    if(!routeName)return "";
    return '<a class="btn small" href="#/'+routeName+'/'+e(n.key)+'">Open existing ONE view →</a>';
  }
  function relationProjection(n) {
    const incoming=relationGroups(n,true), outgoing=relationGroups(n,false);
    const summary=n.source?.kind==="document"&&n.type!=="document"&&n.type!=="section"?"Extracted from styled text or an explicit table row.":"Relationships from maintained source fields and explicit references.";
    return '<section class="om-panel"><div class="om-header"><div><h2>Relationship explorer</h2><p>Follow connected objects in either direction. Select an item to change focus.</p></div><button class="btn small" id="om-export">Export focus JSON ↓</button></div><div class="om-rel-board"><div class="om-rel-side"><h3>Incoming relationships <span>→</span></h3>'+relationCards(incoming)+'</div><div class="om-focus"><small>'+e(label(n.type))+(idLabel(n)?' · '+e(idLabel(n)):'')+'</small><h2>'+e(n.label)+'</h2><p>'+e(summary)+'</p>'+sourceLink(n.source,"Source")+(n.data.status?'<div class="om-focus-status">Recorded status: '+e(n.data.status)+'</div>':'')+nativeLink(n)+'</div><div class="om-rel-side"><h3><span>→</span> Outgoing relationships</h3>'+relationCards(outgoing)+'</div></div></section>';
  }
  function download(n) {
    const m=get(), rel=m.adjacency.get(n.id)||[], ids=new Set([n.id,...rel.flatMap(x=>[x.from,x.to])]);
    const json=JSON.stringify({schema:"ONE-OM/1",pack:D.pack?.id||D.defaultPack,built:D.built,focus:n.id,nodes:[...ids].map(id=>m.nodes.get(id)),relationships:rel},null,2);
    const a=document.createElement("a"), u=URL.createObjectURL(new Blob([json],{type:"application/json"}));a.href=u;a.download="ONE-model-"+n.key.replace(/[^a-zA-Z0-9-]/g,"-")+".json";a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);
  }
  function explore(id) {
    const m=get(), chosen=m.nodes.get(id);
    const focus=chosen || m.nodes.get("process:ACE-AIM-PRS-001") || m.nodes.values().next().value;
    if(!focus)return go404();
    const stats=[["Documents",m.count.document||0],["Processes",m.count.process||0],["Declared transfers",[...m.transfers.values()].reduce((n,t)=>n+t.length,0)],["Risks",m.count.risk||0]];
    page(null,head("ODNA — Operations Map","See how work, information, resources, risk and operational records connect.")+
      '<section class="om-panel odna-study-entry"><div><h2>Explore the operational atlas</h2><p>Visualize documented cross-process interfaces, activities and connected ODNA elements. Add evidence only when needed.</p></div><a class="btn primary" href="#/odna-map">Open ODNA atlas →</a></section><section class="om-panel odna-study-entry"><div><h2>Investigate an operational problem</h2><p>Start with a question about waiting, then explore the work, resources, risk, records and improvement through ODNA.</p></div><a class="btn primary" href="#/odna-investigate">Start investigation →</a></section><div class="om-metrics om-main-metrics">'+stats.map(([l,n])=>'<div><strong>'+nfmt(n)+'</strong><span>'+l+'</span></div>').join("")+'</div><section class="om-panel om-picker"><div><h2>Find an operational element</h2><div class="om-filters"><label>Element type<select id="om-types">'+D.odnaTypes.families.map(f=>'<optgroup label="'+e(f.label)+'">'+f.types.map(x=>x.id).filter(t=>m.count[t]).map(t=>'<option value="'+t+'" '+(t===focus.type?'selected':'')+'>'+e(label(t))+' ('+nfmt(m.count[t])+')</option>').join("")+'</optgroup>').join("")+'</select></label><label>Search by name or ID<input id="om-search" type="search" placeholder="e.g. Management of Change" autocomplete="off"></label></div><div class="om-results" id="om-results"></div></div><div class="om-start"><h3>Explore worked examples</h3>'+[
        ["document:ACE-MOC-PRC-001","MOC · numbered procedures"],["document:ACE-AIM-PRA-001","Asset integrity · roles and frequencies"],["process:ACE-AIM-PRS-001","Inspection · process and artefacts"],["risk:R-PAP-01","Pipeline · risk and controls"],["duty:AA","Area Authority · linked responsibilities"]
      ].filter(([id])=>m.nodes.has(id)).map(([id,l])=>'<a '+attrs(id)+'>'+l+' →</a>').join("")+'</div></section>'+
      '<div class="om-selected"><span>FOCUS</span><b>'+e(label(focus.type))+'</b><h2>'+e(focus.label)+'</h2>'+sourceLink(focus.source)+'</div>'+
      (focus.type==="document"?documentProjection(focus):focus.type==="risk"?riskDiagram(m.riskView(focus.key)):focus.type==="process"?processProjection(focus):focus.type==="step"?ill.activityPanel(illustrations.activityView(m,focus.id)):"")+
      ((focus.type==='process'||focus.type==='step')?'<div class="om-jumps"><a class="btn primary" href="#/odna-investigate/'+e(focus.key)+'">Investigate waiting and improvement →</a></div>':'')+(!['event','action','change','improvement','news'].includes(focus.type)?'<div class="om-jumps"><a class="btn" href="#/odna-map/'+e(encodeURIComponent(focus.id))+'">Visualize connected elements →</a></div>':'')+relationProjection(focus)+'<p class="om-caption">This is a read-only projection of the selected company reality and published sources. Missing links are not automatically deficiencies. Extracted activities are not a newly approved workflow.</p>');
    const select=$("#om-types"),search=$("#om-search"),results=$("#om-results"); let limit=12;
    function draw() {
      const type=select.value, q=OM.normalize(search.value);
      const all=[...m.nodes.values()].filter(n=>n.type===type&&(!q||OM.normalize(n.label+" "+n.key).includes(q))).sort((a,b)=>a.label.localeCompare(b.label));
      results.innerHTML=all.slice(0,limit).map(n=>'<a class="om-result '+(n.id===focus.id?'selected':'')+'" '+attrs(n.id)+'><span>'+e(n.label)+'</span>'+(idLabel(n)?'<small>'+e(idLabel(n))+'</small>':'')+'</a>').join("")+(all.length>limit?'<button class="btn small" id="om-more-results">Show more ('+all.length+' matches)</button>':"")+(all.length===0?'<p class="om-empty">No elements match.</p>':"");
      const more=$("#om-more-results");if(more)more.onclick=()=>{limit+=24;draw();};
    }
    select.onchange=search.oninput=()=>{limit=12;draw();};draw();$("#om-export").onclick=()=>download(focus);
    const transferFilter=$("#odna-transfer-filter");
    if(transferFilter)transferFilter.onchange=()=>{$("#odna-transfer-body").innerHTML=ill.transferRows(illustrations.transferView(m,focus.key,transferFilter.value));};
  }
  route(/^\/operating-model(?:\/(.+))?$/,explore);
  return {documentHeader,sectionFigures,riskDiagram,get,explore,sourceLink};
})();
