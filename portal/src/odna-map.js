/* Source-derived ODNA network projections and optional observational overlay.
   Pure functions; no new topology is created by an evidence file. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.ODNAMap=api;})(globalThis,function(){
  "use strict";
  const operational=new Set(["event","action","change","improvement","news"]);
  const isModelNode=n=>!!n&&!operational.has(n.type);
  const familyOf=(catalogue,type)=>catalogue.families.find(f=>f.types.some(t=>t.id===type))?.id||"information";
  const LENSES=[
    {id:"all",label:"All connections",families:[]},
    {id:"work",label:"Work and decisions",families:["work"],flows:["sequence","branch"]},
    {id:"resources",label:"People and resources",families:["resources"],flows:["people","material","utility"]},
    {id:"knowledge",label:"Information and knowledge",families:["information"],flows:["information"]},
    {id:"risk",label:"Safety and governance",families:["risk","information"],flows:[]},
    {id:"value",label:"Cost and value",families:["value","resources"],flows:["financial"]},
    {id:"feedback",label:"Learning and improvement",families:["feedback","information"],flows:[]}
  ];
  const lensFor=id=>LENSES.find(l=>l.id===id)||LENSES[0];
  const kind=e=>e.transfer?e.transferType:e.relation==="next (process model)"||e.relation==="next (document numbering)"?"sequence":e.relation==="branch (process model)"?"branch":"context";
  const isDesign=(e,model,references=false)=>{
    const a=model.nodes.get(e.from),b=model.nodes.get(e.to);
    return isModelNode(a)&&isModelNode(b)&&(["process","document","protocol"].includes(e.source?.kind)||(references&&e.source?.kind==="register"));
  };
  const processOf=n=>n?.type==="process"?n.key:n?.type==="step"?n.data.process:null;
  const transferId=t=>"transfer:"+t.source.process+"#"+(t.source.index+1);
  const allTransfers=m=>[...m.transfers.values()].flat().map(t=>({...t,id:transferId(t),kind:t.type}));
  function interfaces(model,pid,depth=2,lens="all"){
    const processes=[...model.nodes.values()].filter(n=>n.type==="process");
    const selected=model.nodes.get("process:"+pid);if(!selected)return null;
    const lensDef=lensFor(lens);
    const links=allTransfers(model).map(t=>({...t,actualFrom:t.from,actualTo:t.to,from:"process:"+processOf(model.nodes.get(t.from)),to:"process:"+processOf(model.nodes.get(t.to))})).filter(t=>t.from!==t.to&&model.nodes.has(t.from)&&model.nodes.has(t.to));
    const visible=links.filter(t=>lens==="all"||(lensDef.flows||[]).includes(t.kind));
    const levels=new Map([[selected.id,0]]),q=[selected.id];
    // Walk in both directions; the signed level positions a node, not its causal rank.
    for(let i=0;i<q.length;i++){const id=q[i],level=levels.get(id);if(Math.abs(level)>=depth&&depth!==99)continue;
      for(const t of visible){const next=t.from===id?t.to:t.to===id?t.from:null;if(!next||levels.has(next))continue;
        const sign=level===0?(t.from===id?1:-1):Math.sign(level);
        levels.set(next,level+sign);q.push(next);
      }
    }
    if(depth===99){const other=Math.max(0,...levels.values())+1;for(const p of processes)if(!levels.has(p.id))levels.set(p.id,other);}
    const nodes=[...levels].map(([id,level])=>({node:model.nodes.get(id),level}));
    return {nodes,edges:visible.filter(t=>levels.has(t.from)&&levels.has(t.to)),total:links.length,available:visible.length};
  }
  function activities(model,pid,lens="all"){
    const process=model.nodes.get("process:"+pid);if(!process)return null;
    const p=process.data, stages=(p.stages||[]).map(s=>({name:s.name,ids:[...(s.steps||[])]}));
    const assigned=new Set(stages.flatMap(s=>s.ids));
    const remaining=(p.steps||[]).filter(s=>!assigned.has(s.id)).map(s=>s.id);
    if(remaining.length)stages.push({name:"Other defined activities",ids:remaining});
    const nodes=[],used=new Set();
    for(const [col,s] of stages.entries())for(const id of s.ids){const n=model.nodes.get("step:"+pid+"/"+id);if(n&&!used.has(n.id)){nodes.push({node:n,level:col});used.add(n.id);}}
    const seq=model.edges.filter(e=>used.has(e.from)&&used.has(e.to)&&["sequence","branch"].includes(kind(e))).map((e,i)=>({...e,id:"workflow:"+pid+":"+i,kind:kind(e)}));
    const flows=allTransfers(model).filter(t=>used.has(t.from)||used.has(t.to));
    const external=new Set(flows.flatMap(t=>[t.from,t.to]).filter(id=>!used.has(id)));
    for(const id of external){const n=model.nodes.get(id);if(n)nodes.push({node:n,level:stages.length});}
    if(external.size)stages.push({name:"Connected process interfaces",ids:[]});
    const lenses=lensFor(lens),edges=[...seq,...flows].filter(e=>lens==="all"||(lenses.flows||[]).includes(e.kind));
    return {process,nodes,stages,edges};
  }
  function connections(model,catalogue,id,lens="all",references=false,limit=4){
    const focus=model.nodes.get(id);if(!focus)return null;
    const groups=new Map(),allowed=lensFor(lens).families;
    for(const e of model.adjacency.get(id)||[]){
      if(!isDesign(e,model,references)||e.from===e.to)continue;
      const other=e.from===id?e.to:e.from,n=model.nodes.get(other),family=familyOf(catalogue,n.type);
      // A material/person transfer may link two activities (family work); retain it in that lens.
      if(lens!=="all"&&!allowed.includes(family)&&!(e.transfer&&(lensFor(lens).flows||[]).includes(e.transferType)))continue;
      if(!groups.has(family))groups.set(family,new Map());
      const peers=groups.get(family);if(!peers.has(other))peers.set(other,{node:n,edges:[]});
      peers.get(other).edges.push({...e,kind:kind(e),id:e.transfer?transferId(e):"rel:"+JSON.stringify([e.from,e.relation,e.to,e.detail])});
    }
    const result=catalogue.families.map(f=>{const peers=[...(groups.get(f.id)?.values()||[])];
      peers.sort((a,b)=>Number(b.edges.some(x=>x.transfer))-Number(a.edges.some(x=>x.transfer))||a.node.label.localeCompare(b.node.label));
      return {id:f.id,label:f.label,total:peers.length,peers:peers.slice(0,limit)};
    }).filter(f=>f.total);
    return {focus,groups:result,total:result.reduce((n,g)=>n+g.total,0),shown:result.reduce((n,g)=>n+g.peers.length,0)};
  }
  // A session-only overlay references an existing node or an exact revision-scoped transfer.
  const FIELDS=["odna_id","metric","value","unit","period_start","period_end","kind","source","basis","revision"];
  const clean=x=>String(x??"").trim();
  const iso=x=>/^\d{4}-\d{2}-\d{2}$/.test(x)&&!Number.isNaN(Date.parse(x+"T00:00:00Z"))&&new Date(x+"T00:00:00Z").toISOString().slice(0,10)===x;
  function validateRows(model,input){
    if(!Array.isArray(input))throw Error("Expected an array of observations.");
    if(input.length>30000)throw Error("Maximum 30,000 observations per file.");
    const transfers=new Map(allTransfers(model).map(t=>[t.id,t])),out=[],errors=[],seen=new Set();
    for(const [i,raw] of input.entries()){
      if(!raw||typeof raw!=="object"||Array.isArray(raw)){errors.push("Row "+(i+2)+": invalid record");continue;}
      const r=Object.fromEntries(FIELDS.map(k=>[k,clean(raw[k])])),node=model.nodes.get(r.odna_id),tx=transfers.get(r.odna_id);
      let issue="";
      if(!node&&!tx)issue="unknown ODNA ID";
      else if(node&&!isModelNode(node))issue="observation must target a model element or declared transfer";
      else if(!r.metric||!r.unit||!r.source||!r.basis)issue="metric, unit, source and basis are required";
      else if(!r.value||!Number.isFinite(Number(r.value)))issue="value must be numeric";
      else if(!iso(r.period_start)||!iso(r.period_end)||r.period_start>r.period_end)issue="invalid period; use YYYY-MM-DD";
      else if(!["reported","simulated","planned"].includes(r.kind))issue="kind must be reported, simulated or planned";
      else if(tx&&r.revision!==String(model.nodes.get("process:"+tx.source.process)?.data.revision||""))issue="transfer revision must match the current process revision";
      else if(node&&r.revision&&["process","step"].includes(node.type)&&r.revision!==String((node.type==="process"?node:model.nodes.get("process:"+node.data.process))?.data.revision||""))issue="revision does not match current model";
      else if(FIELDS.some(k=>r[k].length>1000))issue="field exceeds 1,000 characters";
      const dedup=JSON.stringify([r.odna_id,r.metric,r.unit,r.period_start,r.period_end,r.kind,r.revision]);
      if(seen.has(dedup))issue="duplicate observation identity";
      if(issue){errors.push("Row "+(i+2)+": "+issue);continue;}seen.add(dedup);out.push({...r,value:Number(r.value)});
    }
    return {rows:out,errors};
  }
  function parseCSV(input){
    const text=String(input).replace(/^\uFEFF/,""),rows=[];let row=[],field="",quoted=false,afterQuote=false;
    for(let i=0;i<text.length;i++){const c=text[i];
      if(quoted){if(c==='"'){if(text[i+1]==='"'){field+='"';i++;}else{quoted=false;afterQuote=true;}}else field+=c;continue;}
      if(afterQuote&&!['\r','\n',','].includes(c))throw Error("Unexpected characters after a quoted CSV cell.");
      if(c==='"'&&!field&&!afterQuote){quoted=true;continue;}
      if(c===','){row.push(field);field="";afterQuote=false;continue;}
      if(c==='\n'||c==='\r'){if(c==='\r'&&text[i+1]==='\n')i++;row.push(field);rows.push(row);row=[];field="";afterQuote=false;continue;}
      if(c==='"')throw Error("Unquoted CSV quote.");field+=c;
    }
    if(quoted)throw Error("Unclosed CSV quote.");if(field||row.length||afterQuote){row.push(field);rows.push(row);}
    return tableRows(rows);
  }
  function tableRows(rows){
    const headers=(rows.shift()||[]).map(clean);
    if(!FIELDS.filter(k=>k!=="revision").every(k=>headers.includes(k))||new Set(headers).size!==headers.length)throw Error("Missing or duplicate ODNA observation headers. Use a supplied template.");
    return rows.filter(r=>r.some(v=>clean(v))).map(r=>Object.fromEntries(headers.map((h,i)=>[h,r[i]??""])));
  }
  const csv=rows=>[FIELDS.join(","),...rows.map(r=>FIELDS.map(k=>'"'+clean(r[k]).replaceAll('"','""')+'"').join(","))].join("\r\n")+"\r\n";
  function demoRows(model,data,study){
    const result=[];
    for(const n of model.nodes.values())if(n.type==="process"){
      const rev=String(n.data.revision||""),v=study.analyse(model,data,n.key,{revision:rev});
      if(!v?.earliest||!v.latest)continue;
      result.push({odna_id:n.id,metric:"Recorded visits",value:v.rows.reduce((sum,s)=>sum+s.visits,0),unit:"visits",period_start:v.earliest,period_end:v.latest,kind:data.pack?.made_by==="simulated"?"simulated":"reported",source:v.ledger+"_cases / _events · "+(data.pack?.name||"Selected data pack"),basis:v.caseCount+" matching cases, total recorded work-step visits, repeated visits included",revision:rev});
      for(const s of v.rows){
        const common={odna_id:"step:"+n.key+"/"+s.step.id,period_start:v.earliest,period_end:v.latest,kind:data.pack?.made_by==="simulated"?"simulated":"reported",source:v.ledger+"_cases / _events · "+(data.pack?.name||"Selected data pack"),revision:rev};
        for(const [metric,value,unit,basis] of [["Median waiting",s.medianWait,"h",s.validWait+" valid arrival/start visits"],["Median active duration",s.medianWork,"h",s.validWork+" valid start/finish visits"],["Recorded visits",s.visits,"visits",v.caseCount+" matching cases; repeated visits included"]])if(value!==null&&value!==undefined)result.push({...common,metric,value:Math.round(value*100)/100,unit,basis});
      }
    }
    // These are deliberately assumed example transfers, distinct from ledger statistics.
    const example=allTransfers(model).filter(t=>t.source.process==="ACE-AIM-PRS-001"&&t.from.endsWith("/S06")&&t.to.endsWith("/S09"));
    for(const t of example){const material=t.kind==="material";if(!material&&t.kind!=="people")continue;
      result.push({odna_id:t.id,metric:material?"Equipment payload":"Personnel transferred",value:material?120:4,unit:material?"kg":"people",period_start:"2026-11-01",period_end:"2026-11-01",kind:"simulated",source:"Illustrative ODNA transfer scenario (assumption, not ledger)",basis:"One hypothetical mobilisation; not measured or a forecast",revision:String(model.nodes.get("process:"+t.source.process)?.data.revision||"")});
    }
    // Additional example overlays demonstrate cost and assurance without making causal claims.
    const assumed=[
      ["process:ACE-AIM-PRS-001","Scenario campaign cost",12000,"USD","Hypothetical cost of the three listed activities; not allocated across the whole process"],
      ["step:ACE-AIM-PRS-001/S06","Scenario activity cost",6500,"USD","Hypothetical transport and manifest work for one demonstration campaign"],
      ["step:ACE-AIM-PRS-001/S09","Scenario activity cost",4500,"USD","Hypothetical inspection activity for the same campaign"],
      ["step:ACE-AIM-PRS-001/S10","Scenario activity cost",1000,"USD","Hypothetical reporting activity for the same campaign"],
      ["control:C-AIM-004","Scenario control checks passed",80,"%","Hypothetical 4 of 5 checks; not a real assurance result"]
    ];
    for(const [id,metric,value,unit,basis] of assumed){const n=model.nodes.get(id);if(!n)continue;const pid=processOf(n);
      result.push({odna_id:id,metric,value,unit,period_start:"2026-11-01",period_end:"2026-11-01",kind:"simulated",source:"Illustrative ODNA scenario (assumption, not ledger)",basis,revision:pid?String(model.nodes.get("process:"+pid)?.data.revision||""):""});
    }
    return result;
  }
  const metricKey=r=>JSON.stringify([r.metric,r.unit,r.kind]);
  return {LENSES,lensFor,familyOf,isDesign,isModelNode,kind,processOf,transferId,allTransfers,interfaces,activities,connections,FIELDS,validateRows,parseCSV,tableRows,csv,demoRows,metricKey};
});
