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
