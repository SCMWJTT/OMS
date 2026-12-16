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
