/* ODNA investigation: one question, explicit model context, and traceable execution evidence.
   No reconstructed flows, inferred causal relationships, or new operational registers. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.ODNAInvestigation=api;})(globalThis,function(){
  "use strict";
  const HOUR=3600000;
  const med=xs=>{if(!xs.length)return null;const v=[...xs].sort((a,b)=>a-b),i=Math.floor(v.length/2);return v.length%2?v[i]:(v[i-1]+v[i])/2;};
  function stamp(value){
    // ONE logs use local plant-clock timestamps. Interpret consistently as wall-clock
    // elapsed time (no timezone/offset invented); reject missing/invalid values.
    const s=String(value||"").trim().replace(" ","T");
    if(!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?$/.test(s))return null;
    const full=s.length===16?s+":00":s;
    const t=Date.parse(full+"Z");
    return Number.isFinite(t)&&new Date(t).toISOString().slice(0,19)===full?t:null;
  }
  function choices(data,p){
    const cases=((data.registers||{})[p.ledger+"_cases"]||[]).filter(c=>c.process_id===p.id);
    const distinct=k=>[...new Set(cases.map(x=>x[k]).filter(Boolean))].sort();
    return {sites:distinct("site"),revisions:distinct("revision"),years:[...new Set(cases.map(x=>String(x.opened||"").slice(0,4)).filter(y=>/^\d{4}$/.test(y)))].sort()};
  }
  function analyse(model,data,pid,filter={}){
    const p=model.nodes.get("process:"+pid)?.data;if(!p)return null;
    const reg=data.registers||{}, allCases=reg[p.ledger+"_cases"]||[], events=reg[p.ledger+"_events"]||[];
    const candidates=allCases.filter(c=>c.case_id&&c.process_id===pid);
    // Ambiguous case IDs cannot support a defensible join.
    const counts=new Map();for(const c of candidates)counts.set(c.case_id,(counts.get(c.case_id)||0)+1);
    const cases=new Map(candidates.filter(c=>counts.get(c.case_id)===1&&(!filter.site||c.site===filter.site)&&(!filter.revision||c.revision===filter.revision)&&(!filter.year||String(c.opened||"").slice(0,4)===filter.year)).map(c=>[c.case_id,c]));
    const steps=new Map((p.steps||[]).filter(s=>!["start","end"].includes(s.type)).map(s=>[s.id,{step:s,visits:0,wait:[],work:[],rows:[],reasons:new Map(),sites:new Map()}]));
    let earliest="",latest="";
    for(const row of events){
      const c=cases.get(row.case_id), s=steps.get(row.step_id);if(!c||!s)continue;
      s.visits++;
      const a=stamp(row.arrived),b=stamp(row.started),f=stamp(row.finished);
      if(a!==null&&b!==null&&b>=a){
        const w=(b-a)/HOUR;s.wait.push(w);
        const reason=String(row.wait_reason||"").trim()||"Not recorded";
        const r=s.reasons.get(reason)||{reason,hours:0,visits:0};r.hours+=w;r.visits++;s.reasons.set(reason,r);
        const site=String(c.site||"").trim()||"Not recorded";
        const loc=s.sites.get(site)||{site,hours:0,visits:0,wait:[]};loc.hours+=w;loc.visits++;loc.wait.push(w);s.sites.set(site,loc);
        s.rows.push({caseId:c.case_id,site,asset:c.asset_id||"",revision:c.revision||"",arrived:row.arrived,started:row.started,waitHours:w,reason});
      }
      if(b!==null&&f!==null&&f>=b)s.work.push((f-b)/HOUR);
      if(a!==null){const day=String(row.arrived).slice(0,10);if(!earliest||day<earliest)earliest=day;if(!latest||day>latest)latest=day;}
    }
    const rows=[...steps.values()].map(s=>({
      step:s.step,visits:s.visits,validWait:s.wait.length,validWork:s.work.length,
      medianWait:med(s.wait),medianWork:med(s.work),totalWait:s.wait.reduce((a,b)=>a+b,0),
      reasons:[...s.reasons.values()].sort((a,b)=>b.hours-a.hours),
      sites:[...s.sites.values()].map(x=>({site:x.site,visits:x.visits,medianWait:med(x.wait)})).sort((a,b)=>b.medianWait-a.medianWait),
      examples:s.rows.sort((a,b)=>b.waitHours-a.waitHours).slice(0,5)
    }));
    const ranked=rows.filter(s=>s.medianWait!==null).sort((a,b)=>b.medianWait-a.medianWait||b.validWait-a.validWait||a.step.id.localeCompare(b.step.id));
    return {process:p,choices:choices(data,p),caseCount:cases.size,rows,ranked,earliest,latest,ledger:p.ledger};
  }
  function context(model,illustrations,pid,sid){
    const id="step:"+pid+"/"+sid, p=model.nodes.get("process:"+pid), a=illustrations.activityView(model,id);
    if(!a||!p)return null;
    const adj=node=>model.adjacency.get(node)||[];
    const peer=(edge,node)=>model.nodes.get(edge.from===node?edge.to:edge.from);
    const collect=(node,relation,type)=>adj(node).filter(e=>e.relation===relation).map(edge=>({edge,node:peer(edge,node)})).filter(x=>x.node?.type===type);
    const v=illustrations.transferView(model,pid), groups=v.groups.filter(g=>g.from.id===id||g.to.id===id);
    const workflow=adj(id).filter(e=>["next (process model)","branch (process model)"].includes(e.relation)).map(edge=>({edge,node:peer(edge,id)})).filter(x=>x.node?.type==="step");
    return {activity:a,previous:workflow.filter(x=>x.edge.to===id),next:workflow.filter(x=>x.edge.from===id),transfers:{...v,groups,total:groups.reduce((n,g)=>n+g.items.length,0)},objectives:collect(p.id,"serves objective","objective"),
      risks:collect(p.id,"relates to process","risk"),improvements:collect(id,"targets step","improvement"),
      controlRisks:a.controls.flatMap(c=>collect(c.node.id,"relates to risk","risk").map(r=>({control:c.node,...r})))};
  }
  return {analyse,context,choices,stamp,med};
});
