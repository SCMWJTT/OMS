const assert = require("node:assert/strict");
const { build } = require("../../src/operating-model");
const D = require("../../dist/one-data.json");
const m = build(D);
assert.equal(m.count.document,D.docs.length);
assert.equal(m.count.process,D.processes.length);
assert.equal(m.count.step,D.processes.reduce((n,p)=>n+p.steps.length,0));
for(const e of m.edges) {assert(m.nodes.has(e.from));assert(m.nodes.has(e.to));assert(e.source);}
for(const n of m.nodes.values()) {
  assert(n.source,"every node has source");
  if(n.source.kind==="document" && n.source.block!==undefined) {
    const doc=D.docs.find(d=>d.id===n.source.document);
    const section=doc.sections[n.source.sectionIndex];
    assert.equal(doc.revision,n.source.revision);
    assert(section.blocks[n.source.block]);
    if(n.source.row!==undefined) assert(section.blocks[n.source.block].rows[n.source.row]);
    else assert.equal(n.data.text,section.blocks[n.source.block].t);
  }
}
// Snapshot assertions are optional; legitimate document revisions must not block publication.
if (process.argv.includes("--ace-baseline")) {
const seq=m.views.get("ACE-MOC-PRC-001").sequences.find(x=>x.section.endsWith("H207"));
assert.equal(seq.items.length,4);
assert(seq.items.every((v,i)=>v.number===i+1));
assert(seq.items[3].text.includes("Area Authority"));
assert.equal(seq.items[3].actor,"duty:AA");
const t=m.views.get("ACE-AIM-PRA-001").tables.find(x=>x.section.endsWith("H007"));
assert(t.rows.some(row=>row.cells.includes("Pipelines Lead")&&row.actor));
const step=m.nodes.get("step:ACE-AIM-PRS-001/S04");
assert(step);
assert(m.adjacency.get(step.id).some(e=>e.relation==="implements listed control"&&e.to==="control:C-AIM-004"));
const ctrl=m.adjacency.get("control:C-AIM-004");
assert(ctrl.some(e=>e.relation==="defines or cites control"&&m.nodes.get(e.from).type==="control_statement"));
const risk=m.riskView("R-PAP-01");
assert.equal(risk.risk.data.top_event,"Loss of containment from PL-101");
assert(risk.controls.length>0);
for(const t of risk.threats) for(const c of t.controls) assert.equal(c.data.threat.trim().toLowerCase(),t.text.trim().toLowerCase());
assert.equal(new Set([...risk.threats.flatMap(t=>t.controls.map(c=>c.id)),...risk.unallocated.map(c=>c.id)]).size,risk.controls.length);
}
const mini=build({docs:[{id:"TEST",title:"Test",revision:"01",sections:[
  {bm:"s1",title:"Not consecutive",blocks:[{k:"step",t:"1. First"},{k:"step",t:"3. Third"}]},
  {bm:"s2",title:"Not numbered",blocks:[{k:"step",t:"Do the thing"},{k:"step",t:"Do another thing"}]},
  {bm:"s3",title:"Valid",blocks:[{k:"step",t:"1. A"},{k:"step",t:"2. B"},{k:"p",t:"context"},{k:"step",t:"3. C"}]}]
}]});
assert.equal(mini.views.get("TEST").sequences.length,1);
assert.equal(mini.views.get("TEST").sequences[0].items.length,2);
console.log("Operating model tests passed:",m.nodes.size,"objects,",m.edges.length,"relationships,",m.issues.length,"unresolved explicit references.");

// ODNA illustration framework: same source, two focused projections. Validate grammar and endpoint provenance.
const I=require("../../src/odna-illustrations");
const theme=require("../../../standards/illustrations/one-diagram-theme.json");
const registry=require("../../../standards/icons/one-icons.json").icons;
assert.equal(D.diagramTheme.odna.schema,"ONE-ODNA-ILL/1");
for(const icon of [...Object.values(theme.odna.nodeIcons),...Object.values(theme.odna.connections).map(x=>x.icon)]) assert(registry[icon],"Registered icon: "+icon);
for(const p of D.processes) {
  const v=I.transferView(m,p.id);
  for(const g of v.groups) for(const f of g.items) {
    const source=p.flows[f.source.index];
    assert.equal(f.source.process,p.id);assert.equal(f.source.field,"flows");
    assert.equal(f.type,source.type);assert.equal(f.carries,source.carries||"");
    assert(m.adjacency.get(f.from).some(e=>e.transfer&&e.to===f.to&&e.transferType===f.type&&e.detail===f.carries));
    assert(!m.adjacency.get(f.from).some(e=>e.transfer&&e.relation==="next (process model)"));
  }
  for(const type of v.types) assert(I.transferView(m,p.id,type).groups.every(g=>g.items.every(f=>f.type===type)));
}
const R=I.renderer(theme,{esc:x=>String(x??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])),href:id=>"#/operating-model/"+encodeURIComponent(id),icon:k=>"<span data-icon='"+k+"'></span>",source:s=>s.process||s.document||""});
const mock=build({processes:[
  {id:"P1",title:"Test",lanes:[{id:"L1",role:"External technician"}],steps:[{id:"S1",name:"Send",lane:"L1",inputs:["<raw>"],outputs:["Record"]},{id:"S2",name:"Receive"}],
   flows:[{from:"S1",to:"S2",type:"people",carries:"Crew"},{from:"S1",to:"S2",type:"material",carries:"Tools"},{from:"S2",to:"P2",type:"information",carries:"Report"},{from:"S1",to:"MISSING",type:"information",carries:"Unknown"}]},
  {id:"P2",title:"Other process",steps:[]}
]});
const tv=I.transferView(mock,"P1");
assert.equal(tv.total,3);assert.equal(tv.groups.length,2);assert.equal(tv.groups[0].items.length,2);
assert.equal(tv.groups[1].to.id,"process:P2");
assert.equal(mock.issues.filter(x=>x.kind==="Unresolved transfer endpoint").length,1);
assert(!mock.edges.some(e=>e.relation==="next (process model)"&&e.from==="step:P1/S1"));
assert(R.transferPanel(tv).includes("Crew")&&R.transferPanel(tv).includes("Tools"));
const av=I.activityView(mock,"step:P1/S1");
assert.equal(av.lane.role,"External technician");assert(R.activityPanel(av).includes("&lt;raw&gt;"));assert(!R.activityPanel(av).includes("<raw>"));
if(process.argv.includes("--ace-baseline")) {
  const inspect=I.transferView(m,"ACE-AIM-PRS-001");
  assert.equal(inspect.total,7);
  const transport=inspect.groups.find(g=>g.from.key.endsWith("/S06")&&g.to.key.endsWith("/S09"));
  assert.deepEqual(transport.items.map(x=>x.type).sort(),["material","people"]);
  assert(inspect.groups.some(g=>g.to.id==="process:ACE-AIM-PRS-002"));
  const step=I.activityView(m,"step:ACE-AIM-PRS-001/S04");
  assert(step.inputs.includes("Deferral request"));assert(step.outputs.includes("Deferral record with expiry"));
  assert(step.controls.some(x=>x.node.key==="C-AIM-004"));assert(step.artefacts.some(x=>x.relation==="creates"));
  assert(R.activityPanel(step).includes("Deferral record with expiry"));
}
console.log("ODNA illustration tests passed:",[...m.transfers.values()].flat().length,"declared transfers.");

// ODNA problem-led investigation: complete taxonomy, strict joined timing, scope, typed context.
const Study=require("../../src/odna-investigation");
const types=require("../../../standards/operating-model/odna-types.json");
const allTypes=types.families.flatMap(x=>x.types.map(t=>t.id));
assert.deepEqual([...allTypes].sort(),Object.keys(require("../../src/operating-model").TYPES).sort());
for(const f of types.families){assert(registry[f.icon]);assert(f.question);assert(f.types.every(t=>t.features));}
assert.deepEqual(D.odnaTypes,types);
assert.equal(Study.stamp("2026-02-30 08:00"),null);assert.equal(Study.stamp(""),null);
assert.equal(Study.stamp("2026-10-11 08:00")-Study.stamp("2026-10-10 08:00"),86400000);
const testData={processes:[{id:"P",title:"Test process",ledger:"PLOG",revision:"02",steps:[{id:"A",name:"Work A",type:"task"},{id:"B",name:"Work B",type:"task"},{id:"END",name:"End",type:"end"}],flows:[{from:"A",to:"B",type:"information",carries:"Report"}]}],
  registers:{"PLOG_cases":[{case_id:"C1",process_id:"P",revision:"02",site:"A",opened:"2026-01-01 00:00"},{case_id:"C2",process_id:"P",revision:"01",site:"B",opened:"2025-01-01 00:00"},{case_id:"DUP",process_id:"P"},{case_id:"DUP",process_id:"P"}],
  "PLOG_events":[{case_id:"C1",step_id:"A",arrived:"2026-01-01 00:00",started:"2026-01-01 04:00",finished:"2026-01-01 06:00",wait_reason:"transport"},{case_id:"C1",step_id:"A",arrived:"2026-01-02 00:00",started:"2026-01-02 02:00",finished:"2026-01-02 03:00"},{case_id:"C1",step_id:"A",arrived:"2026-01-02 04:00",started:"2026-01-02 02:00"},{case_id:"C1",step_id:"B",arrived:"2026-01-01 06:00",started:"",finished:""},{case_id:"C2",step_id:"A",arrived:"2025-01-01 00:00",started:"2025-01-01 20:00"},{case_id:"UNKNOWN",step_id:"A",arrived:"2026-01-01 00:00",started:"2026-01-01 23:00"},{case_id:"DUP",step_id:"A",arrived:"2026-01-01 00:00",started:"2026-01-01 23:00"}],
  "CI-REG-001":[{ci_id:"CI-1",title:"Test improvement",process_id:"P",step_id:"A"},{ci_id:"CI-2",title:"Different step",process_id:"P",step_id:"B"}]}};
const testModel=build(testData);
const measured=Study.analyse(testModel,testData,"P",{revision:"02",site:"A",year:"2026"}),ma=measured.rows.find(x=>x.step.id==="A");
assert.equal(measured.caseCount,1);assert.equal(ma.visits,3);assert.equal(ma.validWait,2);assert.equal(ma.validWork,2);assert.equal(ma.medianWait,3);assert.equal(ma.medianWork,1.5);assert.equal(ma.totalWait,6);
assert.deepEqual(ma.reasons.map(x=>[x.reason,x.hours]),[["transport",4],["Not recorded",2]]);
assert.equal(measured.ranked.length,1);assert.equal(measured.rows.length,2);assert.equal(Study.analyse(testModel,testData,"P",{site:"unknown"}).ranked.length,0);
assert.equal(Study.analyse(testModel,testData,"P").caseCount,2);
const testContext=Study.context(testModel,I,"P","A");
assert.equal(testContext.transfers.total,1);assert.deepEqual(testContext.improvements.map(x=>x.node.key),["CI-1"]);
for(const p of D.processes){const result=Study.analyse(m,D,p.id);assert(result);assert.equal(result.rows.length,p.steps.filter(x=>!["start","end"].includes(x.type)).length);for(const s of result.ranked){assert(s.validWait<=s.visits);assert(s.medianWait>=0);assert(s.reasons.reduce((a,r)=>a+r.visits,0)===s.validWait);assert(Math.abs(s.reasons.reduce((a,r)=>a+r.hours,0)-s.totalWait)<0.01);assert(Study.context(m,I,p.id,s.step.id));}}
if(process.argv.includes("--ace-baseline")){
 const v=Study.analyse(m,D,"ACE-AIM-PRS-001",{revision:"02"}),s=v.rows.find(r=>r.step.id==="S06"),c=Study.context(m,I,v.process.id,"S06");
 assert.equal(v.caseCount,204);assert.equal(v.ranked[0].step.id,"S06");assert.equal(s.validWait,199);
 assert(Math.abs(s.medianWait-261.28333333333336)<0.00001);assert(s.reasons[0].reason==="batch");assert(c.transfers.total===3);assert(c.improvements.some(x=>x.node.key==="CI-2024-001"));
}
console.log("ODNA investigation tests passed:",types.families.length,"families,",allTypes.length,"element types,",D.processes.length,"processes.");

// Render the investigation routes in a minimal DOM harness; full visual QA is separate.
const vm=require("node:vm"),fs=require("node:fs"),path=require("node:path");
const elements=new Map(),routes=[];
const $test=selector=>{if(!elements.has(selector))elements.set(selector,{innerHTML:"",value:"",focus(){}});return elements.get(selector);};
const ctx=vm.createContext({D,esc:x=>String(x??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])),$:$test,ico:k=>'<span data-icon="'+k+'"></span>',route:(r,f)=>routes.push([r,f]),head:(h,p)=>h+p,page:(_,html)=>{$test("#page").innerHTML=html;},go404:()=>{throw Error("Unexpected 404");},document:{querySelectorAll:()=>[]},console,URL,Blob,setTimeout});
ctx.window=ctx;
for(const f of ["operating-model.js","odna-illustrations.js","odna-investigation.js","operating-model-ui.js","odna-investigation-ui.js"]) vm.runInContext(fs.readFileSync(path.join(__dirname,"../../src",f),"utf8"),ctx,{filename:f});
const investigate=routes.find(([r])=>r.test("/odna-investigate"))[1];
if(process.argv.includes("--ace-baseline")){
 investigate();const h=$test("#odna-study").innerHTML;
 for(const text of ["10.9 days","94.9%","199 / 199","NDT crew by helicopter","NDT equipment by supply boat","CI-2024-001","ODNA types and features","Preceding activities","Following activities","simulated"])assert(h.includes(text),text);
 $test("#odna-study-site").onchange({target:{value:"PAP"}});assert($test("#odna-study").innerHTML.includes('value="PAP" selected'));
 $test("#odna-study-process").onchange({target:{value:"ACE-MOC-PRS-001"}});assert($test("#odna-study").innerHTML.includes('value="ACE-MOC-PRS-001" selected'));
}
for(const p of D.processes.filter(p=>p.steps.some(s=>!["start","end"].includes(s.type)))){
 investigate(p.id);const h=$test("#odna-study").innerHTML;assert(h.includes("Locate the waiting"));assert(h.includes("Learn and decide what to improve"));
}
console.log("ODNA investigation render smoke tests passed.");
