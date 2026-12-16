/* ODNA illustration kit: project existing ONE-OM/1 graph and declared process fields.
   Pure projections are shared by every renderer. No guessed connections or new master data. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.ODNAIllustrations=api;})(globalThis,function(){
  "use strict";
  function transferView(model,processId,type="") {
    const transfers=model.transfers?.get(processId)||[];
    const groups=new Map();
    for(const f of transfers) {
      if(type && f.type!==type)continue;
      const from=model.nodes.get(f.from),to=model.nodes.get(f.to);
      if(!from||!to)continue;
      const key=JSON.stringify([f.from,f.to]);
      if(!groups.has(key))groups.set(key,{from,to,items:[]});
      groups.get(key).items.push(f);
    }
    return {processId,types:[...new Set(transfers.map(x=>x.type))],total:transfers.length,shown:[...groups.values()].reduce((n,g)=>n+g.items.length,0),groups:[...groups.values()]};
  }
  function activityView(model,id) {
    const n=model.nodes.get(id);
    if(n?.type!=="step")return null;
    const s=n.data, p=model.nodes.get("process:"+s.process);
    if(!p)return null;
    const lane=(p.data.lanes||[]).find(x=>x.id===s.lane);
    const edges=(model.adjacency.get(id)||[]).filter(x=>x.from===id);
    const peers = (relations) => edges.filter(x=>relations.includes(x.relation)).map(x=>({relation:x.relation,node:model.nodes.get(x.to),source:x.source,detail:x.detail})).filter(x=>x.node);
    return {step:n,process:p,lane,inputs:s.inputs||[],outputs:s.outputs||[],listedControls:s.controls||[],listedDocRefs:s.doc_refs||[],listedSystems:s.systems||[],
      roles:peers(["lane names role"]),controls:peers(["implements listed control"]),documents:peers(["relies on section or document","delivers commitment"]),
      artefacts:peers(["creates","reads","updates","deletes","touches"]),systems:peers(["uses listed application"]),
      decisions:peers(["next (process model)","branch (process model)"]),threshold:s.threshold||"",targetDays:s.target_days??null};
  }
  function themeVars(theme) {
    // Only trusted, valid theme colours are emitted as inline CSS custom properties.
    const hex=(v,f)=>/^#[0-9a-f]{6}$/i.test(v||"")?v:f;
    return "--odna-ink:"+hex(theme?.ink?.ink,"#17262E")+";--odna-muted:"+hex(theme?.ink?.ink2,"#4E5F68")+";--odna-rule:"+hex(theme?.ink?.line,"#D5DDE0")+";--odna-panel:"+hex(theme?.ink?.panel,"#FFFFFF")+";--odna-ground:"+hex(theme?.ink?.ground,"#EEF1F2")+";--odna-brand:"+hex(theme?.brand?.teal,"#0B5563")+";--odna-tint:"+hex(theme?.brand?.teal_tint,"#DDEBEE");
  }
  function renderer(theme,ctx) {
    const grammar=theme?.odna||{}, icons=grammar.nodeIcons||{}, conn=grammar.connections||{};
    const e=ctx.esc, href=ctx.href, icon=(kind,size=28)=>ctx.icon(icons[kind]||"mo.process",size,{tip:false});
    const namedIcon=(n,kind)=>ctx.icon(n?.data?.icon||icons[kind]||"mo.process",28,{tip:false,colour:/^#[0-9a-f]{6}$/i.test(theme?.brand?.teal||"")?theme.brand.teal:"#0B5563"});
    const link=(n,text)=>'<a href="'+e(href(n.id))+'">'+e(text||n.label)+'</a>';
    const source=(src)=>ctx.source(src);
    const flowStyle=(type)=>(Object.hasOwn(conn,type)?conn[type]:null)||conn.unknown||{label:"Other declared transfer",icon:"flow.handoff",line:"dashed",colour:"#7D8D95"};
    const flowColor=(f)=>/^#[0-9a-f]{6}$/i.test(f.colour||"")?f.colour:"#7D8D95";
    const nodeCard=(n)=>'<div class="odna-node">'+namedIcon(n,n.type==="process"?"activity":n.data?.type==="xor"?"decision":"activity")+'<div><small>'+e(n.type==="step"?n.key.split("/").pop():n.key)+'</small><strong>'+link(n)+'</strong></div></div>';
    function transferRows(v) {
      if(!v.groups.length)return '<p class="om-empty">No explicit transfers are available for this selection.</p>';
      return '<div class="odna-transfers" aria-label="Declared operational transfers">'+v.groups.map(g=>'<div class="odna-transfer-row">'+nodeCard(g.from)+'<div class="odna-payloads">'+g.items.map(f=>{
        const rule=flowStyle(f.type), style=["solid","dashed","dotted","double"].includes(rule.line)?rule.line:"dashed";
        return '<div class="odna-payload" style="--odna-edge:'+flowColor(rule)+';--odna-stroke:'+style+'"><div class="odna-payload-label">'+ctx.icon(rule.icon,24,{tip:false,colour:flowColor(rule)})+'<div><small>'+e(rule.label)+(Object.hasOwn(conn,f.type)?"":" · "+e(f.type))+'</small><b>'+e(f.carries||"Payload not stated")+'</b></div></div><div class="odna-arrow" aria-hidden="true"></div><span class="odna-transfer-source">'+source(f.source)+'</span></div>';
      }).join("")+'</div>'+nodeCard(g.to)+'</div>').join("")+'</div>';
    }
    function transferPanel(v) {
      if(!v.total)return "";
      const opts=v.types.map(t=>'<option value="'+e(t)+'">'+e(flowStyle(t).label)+'</option>').join("");
      return '<section class="om-panel odna-illustration" style="'+themeVars(theme)+'"><div class="om-header"><div><h2>Operational transfers</h2><p>What moves between activities. Select a step to see its operational context.</p></div><label class="odna-filter">Show <select id="odna-transfer-filter"><option value="">All transfers</option>'+opts+'</select></label></div><div class="odna-legend">'+v.types.map(t=>{const f=flowStyle(t);return '<span>'+ctx.icon(f.icon,24,{tip:false,colour:flowColor(f)})+e(f.label)+'</span>'}).join("")+'</div><p class="om-caption">Declared in the process model; arrows show transfers, not the work sequence or measured movements.</p><div id="odna-transfer-body">'+transferRows(v)+'</div></section>';
    }
    function infoGroup(kind,title,items) {
      if(!items.length)return "";
      return '<div class="odna-info-group"><h3>'+icon(kind,24)+e(title)+'</h3><ul>'+items.map(x=>'<li>'+x+'</li>').join("")+'</ul></div>';
    }
    function activityPanel(v) {
      if(!v)return "";
      const s=v.step.data, safeList=xs=>xs.map(e);
      const controls=v.listedControls.map(c=>{const known=v.controls.find(x=>x.node.key===c);return known?link(known.node,c)+" · "+e(known.node.label):e(c)+" (unresolved register link)";});
      const docs=v.documents.map(x=>link(x.node)+" · "+source(x.node.source));
      const docRefs=v.listedDocRefs.filter(r=>!v.documents.some(x=>x.node.source?.document===r.split("#")[0]&&(!r.includes("#")||x.node.source?.section===r.split("#")[1]))).map(r=>e(r)+" (unresolved section link)");
      const roles=v.roles.length?v.roles.map(x=>link(x.node)):v.lane?[e(v.lane.role||v.lane.id)]:[];
      const io=(side,title,items)=>'<div class="odna-io"><h3>'+icon(side,26)+e(title)+'</h3>'+(items.length?'<ul>'+safeList(items).map(x=>'<li>'+x+'</li>').join("")+'</ul>':'<p class="om-caption">Not stated in the model.</p>')+'</div>';
      const artefacts=v.artefacts.map(x=>e(x.relation)+" · "+link(x.node));
      const systems=v.listedSystems.map(z=>{const m=v.systems.find(x=>x.node.key===z);return m?link(m.node):e(z);});
      return '<section class="om-panel odna-illustration" style="'+themeVars(theme)+'"><div class="om-header"><div><h2>Activity context</h2><p>Prescribed work · source-defined inputs, outputs, roles and controls.</p></div>'+source(v.step.source)+'</div>'+
        '<div class="odna-context-top">'+infoGroup("control","Listed controls",controls)+infoGroup("document","Referenced requirements / commitments",[...docs,...docRefs])+(v.threshold?infoGroup("target","Stated constraint",[e(v.threshold)]):"")+'</div>'+
        '<div class="odna-context">'+io("input","Inputs",v.inputs)+'<div class="odna-context-arrow" aria-hidden="true">→</div><div class="odna-activity">'+namedIcon(v.step,s.type==="xor"?"decision":"activity")+'<small>'+e(s.id)+'</small><h3>'+e(v.step.label)+'</h3>'+(roles.length?'<div class="odna-lane">'+icon("role",24)+'<span>'+roles.join(", ")+'</span></div>':'<p>Role not stated.</p>')+(v.lane?.role&&v.roles.length?'<small>'+e(v.lane.role)+'</small>':"")+(v.targetDays!==null?'<p>Modelled time target: '+e(v.targetDays)+' days</p>':"")+'</div><div class="odna-context-arrow" aria-hidden="true">→</div>'+io("output","Outputs",v.outputs)+'</div>'+
        '<div class="odna-context-bottom">'+infoGroup("artefact","Declared artefact use",artefacts)+infoGroup("application","Listed systems",systems)+infoGroup("activity","Explicit next steps / branches",v.decisions.map(x=>link(x.node)+(x.detail?" · "+e(x.detail):"")))+'</div><p class="om-caption">Inputs and outputs retain their source wording. Context is not proof of execution or compliance.</p></section>';
    }
    return {transferPanel,transferRows,activityPanel,icon,flowStyle};
  }
  return {transferView,activityView,renderer,themeVars};
});
