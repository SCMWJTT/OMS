/* ONE operating model: deterministic, read-only projection of controlled documents,
   process definitions and the selected company reality. No inferred workflow. */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.ONEOperatingModel = api;
})(globalThis, function () {
  "use strict";
  const TYPES = {
    document: "Document", section: "Section", requirement: "Requirement", responsibility: "Responsibility",
    approval: "Approval", record: "Record requirement", control_statement: "Control statement",
    activity: "Document activity", role: "Job role", duty: "OMS duty", person: "Person",
    function: "Function", site: "Site", system: "Management system", process: "Process",
    step: "Process step", artefact: "Process artefact", application: "Application",
    risk: "Risk", control: "Control", asset: "Asset", sce: "Safety critical element",
    objective: "Objective", kpi: "KPI", event: "Event", action: "Action", change: "Change",
    improvement: "Improvement", opportunity: "Opportunity", news: "News"
  };
  const BLOCKS = { req:"requirement", resp:"responsibility", appr:"approval", rec:"record", ctl:"control_statement", step:"activity" };
  const arr = x => Array.isArray(x) ? x : x == null || x === "" ? [] : [x];
  const split = x => arr(x).flatMap(v => typeof v === "string" ? v.split(";").map(s=>s.trim()).filter(Boolean) : []);
  const normalize = x => String(x || "").trim().toLowerCase().replace(/\s+/g," ");
  const ref = (type,id) => type + ":" + id;
  const idText = x => String(x || "").trim();
  function build(d) {
    const transfers = new Map(), pending = [], nodes = new Map(), edges = [], edgeKeys = new Set(), views = new Map(), sectionIds = new Map(), issues = [];
    const reg = d.registers || {}, company = d.company || {}, roles = new Map();
    function add(type, key, label, data, source) {
      if (!key) return null;
      const id = ref(type,key);
      if (!nodes.has(id)) nodes.set(id,{id,type,key,label:label || key,data:data || {},source});
      return id;
    }
    function link(from, relation, to, source, detail="", meta={}) {
      if (!nodes.has(from) || !nodes.has(to)) return;
      const k = JSON.stringify([from,relation,to,detail]);
      if (!edgeKeys.has(k)) { edgeKeys.add(k); edges.push({from,relation,to,source,detail,...meta}); }
    }
    function links(from, relation, type, ids, source) {
      split(ids).forEach(id=>link(from,relation,ref(type,id),source));
    }
    const structured = (register, key) => ({kind:"register", register, key});
    const processSource = (process, step) => ({kind:"process",process,step});
    function roleName(name, id) {
      if (!name) return;
      const key=normalize(name);
      if (!roles.has(key)) roles.set(key,new Set());
      roles.get(key).add(id);
    }
    function resolveRole(name) {
      const n = normalize(name).replace(/^the /,"");
      const ids=roles.get(n); return ids?.size===1 ? [...ids][0] : null;
    }
    function actorFromText(t, isStep=false) {
      // A named subject followed by a normative verb or a role-labelled duty.
      // Do not interpret mentions, passive constructions or compound actors as assignment.
      const x = t.replace(/^\s*\d+[.)]\s*/,"").trim();
      const colon = x.match(/^([^:]{1,100}):\s/);
      if (colon && resolveRole(colon[1])) return resolveRole(colon[1]);
      const keys = [...roles.keys()].sort((a,b)=>b.length-a.length);
      const l = normalize(x).replace(/^the /,"");
      const key = keys.find(k=>l.startsWith(k+" ") && (isStep ? /^(shall|must|records?|identif(?:y|ies)|assigns?|determines?|review[s]?|approves?|verif(?:y|ies)|authori[sz]es?|confirms?|checks?|establishes?|prepares?|issues?|maintains?|validates?|accepts?|assesses?|completes?|closes?|submits?|ensures?)\b/ : /^(shall|must)\b/).test(l.slice(k.length+1)));
      return key ? resolveRole(key) : null;
    }
    function namedRole(name) {
      // Explicit owner fields may contain a person's name followed by the role.
      return resolveRole(name) || resolveRole(String(name||"").split(/\s+[—–]\s+/).pop());
    }
    
    for (const x of company.roles || []) {
      const id=add("role",x.role_id,x.title,x,structured("company roles",x.role_id));
      [x.title,x.role_id,...split(x.aliases)].forEach(n=>roleName(n,id));
    }
    for (const x of company.omsRoles || []) {
      const id=add("duty",x.oms_role_id,x.name,x,structured("OMS roles",x.oms_role_id));
      [x.name,x.oms_role_id].forEach(n=>roleName(n,id));
    }
    for (const x of company.functions || []) add("function",x.code,x.name,x,structured("company functions",x.code));
    for (const x of company.sites || []) add("site",x.site_code,x.name,x,structured("company sites",x.site_code));
    for (const x of d.people || []) add("person",x.id,x.n,{role:x.t,status:x.st},structured("company people",x.id));
    for (const [k,x] of Object.entries(d.protocol?.systems || {})) add("system",k,x.name,x,{kind:"protocol",key:k});
    for (const x of d.docs || []) {
      const doc=add("document",x.id,x.title,{revision:x.revision,status:x.status,layer:x.layer,owner:x.owner},{kind:"document",document:x.id,revision:x.revision});
      const ds=views.set(x.id,{sections:[],sequences:[],tables:[],statements:[],processes:[]}).get(x.id);
      (x.sections || []).forEach((s,si)=>{
        const key=x.id+"@"+x.revision+"/"+(s.bm || "section-"+si);
        const src={kind:"document",document:x.id,revision:x.revision,section:s.bm,title:s.title,sectionIndex:si};
        const sid=add("section",key,s.title,{tags:s.tags||[]},src);
        if(s.bm) sectionIds.set(x.id+"#"+s.bm,sid);
        link(doc,"contains",sid,src); ds.sections.push(sid);
        let run=[];
        function flush() {
          // A local sequence is only valid when numbering visibly starts at 1 and is consecutive.
          if(run.length>=2 && run.every((v,i)=>v.number===i+1)) {
            const seq={section:s.bm,sectionId:sid,title:s.title,items:run};
            ds.sequences.push(seq);
            run.slice(1).forEach((v,i)=>link(run[i].id,"next (document numbering)",v.id,v.source));
          }
          run=[];
        }
        (s.blocks||[]).forEach((b,bi)=>{
          const source={...src,block:bi};
          if(b.k!=="step") flush();
          if(BLOCKS[b.k] && b.t && !b.hid) {
            const type=BLOCKS[b.k], key2=key+"/b"+bi;
            const bid=add(type,key2,b.t,{text:b.t,controls:b.c||[]},source);
            link(sid,"states",bid,source); ds.statements.push(bid);
            const actor=actorFromText(b.t,b.k==="step");
            if(actor) link(bid,"named actor",actor,source,"Exact role subject or labelled responsibility");
            if(b.k==="step") {
              const m=b.t.match(/^\s*(\d+)[.)]\s*(.+)$/s);
              if(!m) flush();
              else { if(+m[1]===1) flush(); run.push({id:bid,number:+m[1],text:m[2],actor,source}); }
            }
            for(const c of b.c||[]) {
              // Control nodes are added later; defer explicit identifiers.
              pending.push([bid,"defines or cites control",ref("control",c),source]);
            }
          }
          if(b.k==="table" && Array.isArray(b.rows) && b.rows.length>1) {
            const h=b.rows[0].map(normalize);
            const roleCol=h.findIndex(v=>["role","owner","responsible role","accountable role","role / owner"].includes(v));
            const workCol=h.findIndex(v=>["activity","pipeline activity","key duty / record","responsibility","responsibilities","key responsibility","duty","key duties","task","accountability","accountabilities"].includes(v));
            if(roleCol>=0 && workCol>=0 && roleCol!==workCol) {
              const t={section:s.bm,sectionId:sid,title:s.title,headers:b.rows[0],roleCol,workCol,rows:[]};
              b.rows.slice(1).forEach((row,ri)=>{
                if(!row[workCol] || !row[roleCol]) return;
                const rowSrc={...source,row:ri+1};
                const actor=resolveRole(row[roleCol]);
                const rid=add("activity",key+"/b"+bi+"/r"+(ri+1),row[workCol],{cells:row,headers:b.rows[0],role:row[roleCol]},rowSrc);
                link(sid,"lists activity or duty",rid,rowSrc);
                if(actor) link(rid,"table names role",actor,rowSrc);
                t.rows.push({id:rid,actor,cells:row,source:rowSrc});
              });
              if(t.rows.length) { ds.tables.push(t); }
            }
          }
          for(const r of b.r||[]) pending.push([sid,"references document",ref("document",r),source]);
        });
        flush();
      });
    }
    function docTarget(value) {
      const [doc,bm]=idText(value).split("#");
      return bm ? sectionIds.get(doc+"#"+bm) : ref("document",doc);
    }
    for(const p of d.processes||[]) {
      const ps=processSource(p.id);
      const pid=add("process",p.id,p.title,p,ps);
      for(const s of p.steps||[]) add("step",p.id+"/"+s.id,s.name,{...s,process:p.id},processSource(p.id,s.id));
      for(const a of p.artefacts||[]) add("artefact",p.id+"/"+a.id,a.name,{...a,process:p.id},ps);
      for(const a of p.artefacts||[]) if(a.system) add("application",a.system,a.system.replace(/^sys\./,""),{},ps);
      for(const s of p.steps||[]) for(const sys of s.systems||[]) add("application",sys,sys,{},ps);
      const docs=new Set([p.parent,p.policy,...arr(p.policies_also)].filter(Boolean));
      for(const cr of p.commitments||[]) {
        docs.add(cr.split("#")[0]); const t=docTarget(cr);
        if(t) link(pid,"delivers commitment",t,ps);
      }
      for(const s of p.steps||[]) for(const r of s.doc_refs||[]) docs.add(r.split("#")[0]);
      for(const docId of docs) {
        link(pid,"linked document",ref("document",docId),ps);
        if(views.has(docId)) views.get(docId).processes.push(p.id);
      }
    }
    const registers=[
      ["risk","RSK-REG-001","risk_id","title"],["control","RSK-REG-002","control_id","statement"],
      ["asset","AIM-REG-002","asset_id","title"],["sce","AIM-REG-001","sce_id","title"],
      ["objective","OMS-REG-001_objectives","objective_id","title"],["kpi","PRF-REG-001_kpis","kpi_id","name"],
      ["event","INC-REG-001_events","event_id","title"],["action","INC-REG-001_actions","action_id","title"],
      ["change","MOC-REG-001","moc_id","title"],["improvement","CI-REG-001","ci_id","title"],
      ["opportunity","OMS-REG-001_opportunities","opportunity_id","title"]
    ];
    for(const [type,register,key,label] of registers) for(const x of reg[register]||[]) add(type,x[key],x[label],x,structured(register,x[key]));
    for(const n of d.news||[]) add("news",n.id,n.title,{date:n.date,site:n.site,links:n.links}, {kind:"news",key:n.id});
    // Every relationship below is backed by a field, exact ID, or an explicitly styled paragraph/table.
    for(const [from,relation,to,source] of pending) { if(nodes.has(to)) link(from,relation,to,source); else if(relation==="defines or cites control") issues.push({kind:"Unresolved control ID",from,to,source}); }
    for(const x of company.roles||[]) {
      const id=ref("role",x.role_id), src=nodes.get(id)?.source;
      links(id,"belongs to","function",x.function,src); links(id,"reports to","role",x.reports_to,src); links(id,"dotted line to","role",x.dotted_to,src); links(id,"applies at","site",x.sites,src);
    }
    for(const x of company.omsRoles||[]) {
      const id=ref("duty",x.oms_role_id),src=nodes.get(id)?.source;
      links(id,"held by","role",x.held_by,src); links(id,"defined in","document",x.defined_in,src);
    }
    for(const x of d.people||[]) {const id=ref("person",x.id),src=nodes.get(id)?.source; links(id,"holds job role","role",x.r,src); links(id,"based at","site",x.s,src);}
    for(const x of d.docs||[]) {
      const id=ref("document",x.id),src=nodes.get(id)?.source;
      const sys=x.id.split("-")[1];link(id,"numbered under system",ref("system",sys),src);
      const actor=namedRole(x.owner);if(actor)link(id,"named owner role",actor,src);
      if(x.parent)link(id,"parent document",ref("document",x.parent),src);
    }
    for(const p of d.processes||[]) {
      const pid=ref("process",p.id), ps=processSource(p.id);
      links(pid,"serves objective","objective",p.objectives,ps);
      const owner=namedRole(p.owner);if(owner)link(pid,"named owner role",owner,ps);
      for(const s of p.steps||[]) {
        const sid=ref("step",p.id+"/"+s.id), ss=processSource(p.id,s.id);
        link(pid,"contains step",sid,ss);
        const lane=arr(p.lanes).find(l=>l.id===s.lane);
        if(lane) {const a=nodes.has(ref("role",lane.role_id))?ref("role",lane.role_id):nodes.has(ref("duty",lane.role_id))?ref("duty",lane.role_id):resolveRole(lane.role); if(a)link(sid,"lane names role",a,ss); }
        for(const x of s.next||[]) link(sid,"next (process model)",ref("step",p.id+"/"+x),ss);
        for(const x of s.branches||[]) link(sid,"branch (process model)",ref("step",p.id+"/"+x.to),ss,x.label||"");
        for(const r of s.doc_refs||[]) { const t=docTarget(r); if(t && nodes.has(t)) link(sid,"relies on section or document",t,ss); else issues.push({kind:"Unresolved document reference",from:sid,reference:r,source:ss}); }
        if(s.commitment) {const t=docTarget(s.commitment); if(t)link(sid,"delivers commitment",t,ss);}
        links(sid,"implements listed control","control",s.controls,ss);
        for(const t of s.touch||[]) link(sid,({C:"creates",R:"reads",U:"updates",D:"deletes"})[t.op]||"touches",ref("artefact",p.id+"/"+t.a),ss);
        for(const a of s.systems||[]) link(sid,"uses listed application",ref("application",a),ss);
      }
      for(const a of p.artefacts||[]) {const aid=ref("artefact",p.id+"/"+a.id);link(pid,"uses artefact",aid,ps);if(a.doc)link(aid,"backed by document",ref("document",a.doc),ps);if(a.system)link(aid,"in application",ref("application",a.system),ps);}
      // A declared transfer is not a next step. Retain its exact endpoints, category, payload,
      // and process field/index. Do not merge payload names into canonical artefact IDs.
      const endpoint = raw => {
        const local=ref("step",p.id+"/"+raw), other=ref("process",raw);
        return nodes.has(local)?local:nodes.has(other)?other:null;
      };
      const tx=[];
      for(const [index,f] of (p.flows||[]).entries()) {
        const from=endpoint(f.from),to=endpoint(f.to);
        const source={...ps,field:"flows",index};
        if(!from||!to) {issues.push({kind:"Unresolved transfer endpoint",process:p.id,from:f.from,to:f.to,source});continue;}
        const type=String(f.type||"unknown"), carries=String(f.carries||"");
        const item={from,to,type,carries,source};
        tx.push(item);
        link(from,"declared transfer: "+type,to,source,carries,{transfer:true,transferType:type});
      }
      transfers.set(p.id,tx);
    }
    for(const [type,register,key] of registers) for(const x of reg[register]||[]) {
      const id=ref(type,x[key]),src=structured(register,x[key]);
      const owner=namedRole(x.owner);if(owner)link(id,"named owner role",owner,src);
      links(id,"at site","site",x.site,src);links(id,"in system","system",x.system,src);
      links(id,"relates to asset","asset",x.asset_id||x.asset_ids,src);
      links(id,"relates to SCE","sce",x.sce_id,src);
      links(id,"relates to process","process",x.process_id||x.process||x.processes||x.process_planned,src);
      links(id,"relates to risk","risk",x.risk_id||x.risk_ids||x.risks,src);
      links(id,"serves objective","objective",x.objective_id,src);
      links(id,"relates to control","control",x.controls,src);
      if(type==="control") {for(const v of split(x.doc_ref)){const t=docTarget(v);if(t)link(id,"register cites document or section",t,src);}}
      if(type==="event") {links(id,"tested control","control",x.controls_tested,src);links(id,"failed control","control",x.controls_failed,src);}
      if(type==="change") links(id,"lists affected document","document",x.documents,src);
      if(type==="action"||type==="change") links(id,"linked event","event",x.event_id,src);
      if(type==="improvement") {links(id,"linked change","change",x.moc_id,src);if(x.step_id&&x.process_id)link(id,"targets step",ref("step",x.process_id+"/"+x.step_id),src);}
    }
    const newsTypes={EV:"event",RISK:"risk",KPI:"kpi",DOC:"document",MOC:"change",CI:"improvement",CONTROL:"control",PROCESS:"process",ASSET:"asset",ACTION:"action"};
    for(const x of d.news||[]) for(const l of x.links||[]) {const type=newsTypes[l.kind];if(type)link(ref("news",x.id),"story references",ref(type,l.id),{kind:"news",key:x.id});}
    const adjacency=new Map();
    for(const e of edges) for(const id of [e.from,e.to]) {if(!adjacency.has(id))adjacency.set(id,[]);adjacency.get(id).push(e);}
    const count={};for(const n of nodes.values())count[n.type]=(count[n.type]||0)+1;
    function riskView(key) {
      const n=nodes.get(ref("risk",key));if(!n)return null;
      const x=n.data, threats=split(x.threats), consequences=split(x.consequences);
      const controls=[...new Set((adjacency.get(n.id)||[]).map(e=>e.from===n.id?e.to:e.from).filter(id=>nodes.get(id)?.type==="control"))].map(id=>nodes.get(id));
      const match=t=>controls.filter(c=>normalize(c.data.position)==="preventive" && normalize(c.data.threat)===normalize(t));
      const matched=new Set(threats.flatMap(t=>match(t).map(c=>c.id)));
      return {risk:n,threats:threats.map(text=>({text,controls:match(text)})),consequences,controls,unallocated:controls.filter(c=>!matched.has(c.id))};
    }
    return {nodes,edges,adjacency,views,sectionIds,issues,count,riskView,transfers};
  }
  return {TYPES,BLOCKS,build,ref,normalize};
});
