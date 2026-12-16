/* Problem-led front end for the same ODNA model and the existing process ledger. */
const ODNAStudyUI=(()=>{
  const I=window.ODNAInvestigation, V=window.ODNAIllustrations, M=window.ONEOperatingModel;
  const e=esc, key=(id)=>"#/operating-model/"+encodeURIComponent(id);
  const link=(n,label)=>n?'<a href="'+e(key(n.id))+'">'+e(label||n.label)+'</a>':"";
  const fmt=(h)=>h===null||h===undefined?"Not available":h>=24?(h/24).toFixed(1)+" days":h.toFixed(1)+" h";
  const number=n=>Number(n).toLocaleString();
  const option=(v,l,chosen)=>'<option value="'+e(v)+'"'+(v===chosen?' selected':'')+'>'+e(l)+'</option>';
  const source=s=>ONEModelUI.sourceLink(s,"Source");
  const ill=V.renderer(D.diagramTheme,{esc:e,href:key,icon:ico,source});
  const family=(id)=>D.odnaTypes.families.find(f=>f.id===id);
  const familyHead=(id)=>{const f=family(id);return '<div class="odna-family-head">'+ico(f.icon,30,{tip:false})+'<div><h3>'+e(f.label)+'</h3><p>'+e(f.question)+'</p></div></div>';};
  const detailList=(items)=>items.length?'<ul class="odna-study-list">'+items.map(x=>'<li>'+x+'</li>').join("")+'</ul>':'<p class="om-empty">No explicit link in the selected source.</p>';
  const typesPanel=()=>'<details class="om-panel odna-type-catalogue"><summary><b>ODNA types and features</b> · the common language behind these views</summary><p class="om-caption">The six families group existing source-defined element types; they are not six separate databases. Features are used when available and relevant, not mandatory empty fields.</p><div class="odna-family-grid">'+D.odnaTypes.families.map(f=>'<section class="odna-family">'+familyHead(f.id)+'<dl>'+f.types.map(t=>'<dt>'+e(M.TYPES[t.id]||t.id)+'</dt><dd>'+e(t.features)+'</dd>').join("")+'</dl></section>').join("")+'</div><h3>Features that connect or measure the elements</h3><div class="odna-feature-grid">'+D.odnaTypes.projectedFeatures.map(f=>'<div><b>'+e(f.id.replaceAll("_"," "))+'</b><p>'+e(f.features)+'</p></div>').join("")+'</div></details>';
  function progressBar(value,max,kind="wait"){
    const w=max>0?Math.max(0,Math.min(100,100*value/max)):0;
    return '<div class="odna-study-track" aria-hidden="true"><span class="'+kind+'" style="width:'+w.toFixed(2)+'%"></span></div>';
  }
  function measureCards(v,s) {
    return '<div class="om-metrics odna-study-metrics">'+[
      [s.validWait===0?"—":fmt(s.medianWait),"Typical wait before start"],
      [s.validWork===0?"—":fmt(s.medianWork),"Typical active duration"],
      [number(s.validWait)+" / "+number(s.visits),"Visits with valid waiting timestamps"],
      [s.validWait===0?"—":number(Math.round(s.totalWait))+" h","Total recorded waiting across visits"]
    ].map(([n,l])=>'<div><strong>'+e(n)+'</strong><span>'+e(l)+'</span></div>').join("")+'</div>';
  }
  function waitMap(v,s){
    const max=v.ranked[0]?.medianWait||0;
    const rank=v.ranked.findIndex(x=>x.step.id===s.step.id);
    return '<section class="om-panel odna-study-block"><div class="om-header"><div><h2>2. Locate the waiting</h2><p>Compare the median waiting time for each modelled activity, using valid case visits in this scope. Select a bar to investigate a different activity.</p></div></div>'+
      (rank>=0?'<p class="odna-study-finding"><b>'+e(s.step.name)+'</b> ranks '+(rank+1)+' of '+v.ranked.length+' activities with measured waits. This is a signal for investigation, not proof of a capacity bottleneck.</p>':'<p class="om-empty">This activity has no valid waiting timestamps in the selected scope.</p>')+
      (v.ranked.length?'<div class="odna-study-bars">'+v.ranked.map(r=>'<button type="button" class="odna-study-bar'+(r.step.id===s.step.id?' active':'')+'" data-study-step="'+e(r.step.id)+'" aria-pressed="'+(r.step.id===s.step.id)+'"><span>'+e(r.step.id+' · '+r.step.name)+'</span>'+progressBar(r.medianWait,max)+'<b>'+e(fmt(r.medianWait))+'</b><small>'+number(r.validWait)+' visits</small></button>').join("")+'</div>':'<p class="om-empty">No valid observed wait data. Continue to the prescribed activity map below.</p>')+
      '<p class="om-caption">Waiting = start − arrival; active duration = finish − start. Medians describe recorded visits, including repeats. Unstarted visits and invalid dates are excluded from the relevant measure; waiting totals are summed visit-hours, not process elapsed time or lost production.</p></section>';
  }
  function reasons(s){
    if(!s.validWait)return '<p class="om-empty">No measured waits in this scope.</p>';
    if(s.totalWait===0)return '<p>No positive waiting time recorded among the valid visits.</p>';
    return '<div class="odna-study-reasons">'+s.reasons.filter(r=>r.hours>0).map(r=>'<div><div><span>'+e(r.reason)+'</span><b>'+((100*r.hours/s.totalWait).toFixed(1))+'%</b></div>'+progressBar(r.hours,s.totalWait)+'<small>'+e(fmt(r.hours))+' · '+number(r.visits)+' timed visits</small></div>').join("")+'</div><p class="om-caption">Share of total recorded wait hours by the logged reason, including “Not recorded”. A reason code describes the record; it does not establish root cause.</p>';
  }
  function evidence(v,s,filter){
    const sample=s.examples.length?'<details class="odna-study-sample"><summary>Show 5 longest timed visits (or fewer if unavailable)</summary><div class="om-table-scroll"><table class="om-table"><thead><tr><th>Case / asset</th><th>Site / revision</th><th>Arrival → start</th><th>Wait / reason</th></tr></thead><tbody>'+s.examples.map(r=>'<tr><td>'+e(r.caseId)+(r.asset?'<br>'+e(r.asset):'')+'</td><td>'+e(r.site+' / '+r.revision)+'</td><td>'+e(r.arrived)+'<br>'+e(r.started)+'</td><td>'+e(fmt(r.waitHours))+'<br>'+e(r.reason)+'</td></tr>').join("")+'</tbody></table></div></details>':'';
    return '<section class="om-panel odna-study-block"><h2>4. Understand what the records tell us</h2><div class="odna-family-grid two"><section class="odna-family">'+familyHead("value")+'<h4>Recorded reasons for waiting</h4>'+reasons(s)+'</section><section class="odna-family">'+familyHead("resources")+'<h4>Compare by recorded site</h4>'+detailList(s.sites.map(x=>'<b>'+e(x.site)+'</b> · '+e(fmt(x.medianWait))+' median wait · '+number(x.visits)+' timed visits'))+'<p class="om-caption">Site and asset context come from matching case IDs, not inferred asset ownership.</p></section></div>'+
      '<p class="om-caption">Execution source: '+e(v.ledger||"No ledger defined")+'_cases / _events · '+e(D.pack?.name||D.defaultPack||"Active data pack")+' · '+number(v.caseCount)+' matching cases · event arrivals '+e(v.earliest||"not available")+' to '+e(v.latest||"not available")+'. Year filters apply to case opening year. '+(D.pack?.made_by==="simulated"?"These are simulated demonstration records, not actual company performance.":"Check the selected pack’s source and currency.")+'</p>'+sample+'<div class="om-jumps"><a href="#/process/'+e(v.process.id)+'/'+e(s.step.id)+'">Open original process evidence and metrics →</a></div></section>';
  }
  function contextPanel(v,c,measure){
    const a=c.activity,s=a.step.data;
    const flow=c.transfers.groups.length?'<div class="odna-illustration" style="'+V.themeVars(D.diagramTheme)+'">'+ill.transferRows(c.transfers)+'</div>':'<p class="om-empty">No explicit transfer involving this activity is defined. This is not evidence that nothing moves.</p>';
    const routeNode=(x)=>'<div class="odna-node">'+ico(x.node.data.icon||"mo.process",24,{tip:false})+'<div><small>'+e(x.edge.relation.startsWith("branch")?"Branch"+(x.edge.detail?" · "+x.edge.detail:""):"Next step")+'</small><strong>'+link(x.node)+'</strong></div></div>';
    const side=(items,title)=>'<div class="odna-local-side"><h4>'+title+'</h4>'+(items.length?items.map(routeNode).join(""):'<p class="om-caption">No explicit '+title.toLowerCase()+' in this model.</p>')+'</div>';
    const local='<div class="odna-illustration" style="'+V.themeVars(D.diagramTheme)+'"><div class="odna-local">'+side(c.previous,"Preceding activities")+'<div class="odna-context-arrow" aria-hidden="true">→</div><div class="odna-activity"><h3>'+link(a.step)+'</h3><div class="odna-local-measure"><span><b>'+e(fmt(measure.medianWait))+'</b> median wait</span><span><b>'+e(fmt(measure.medianWork))+'</b> median active</span></div></div><div class="odna-context-arrow" aria-hidden="true">→</div>'+side(c.next,"Following activities")+'</div></div><p class="om-caption">Explicit immediate work sequence and branches from the current process model; the centre overlays the selected case-visit median. No transfer arrow or sequence is inferred from timing.</p>';
    const objectives=c.objectives.map(x=>link(x.node)+' · '+source(x.edge.source));
    const risks=c.risks.map(x=>link(x.node)+' · '+source(x.edge.source));
    const cr=c.controlRisks.map(x=>link(x.control,x.control.key)+' is linked in the register to '+link(x.node)+' · '+source(x.edge.source));
    return '<section class="om-panel odna-study-block"><h2>3. See the operation around this activity</h2><p class="om-caption">These ODNA features explain the setting in which the measured wait occurred. Current design revision '+e(v.process.revision||"not stated")+'; historical evidence may follow earlier revisions.</p><div class="odna-family-grid"><section class="odna-family">'+familyHead("work")+'<p>Use the activity, input, output and sequence to locate the point at which work is held.</p><p>'+link(a.step)+' · '+e(s.id)+'</p></section><section class="odna-family">'+familyHead("information")+'<p>Use the records and systems to identify what must be ready and where to check it.</p>'+detailList(a.artefacts.map(x=>e(x.relation)+' '+link(x.node)))+'</section><section class="odna-family">'+familyHead("risk")+'<p>Use controls and requirements to avoid improving speed by bypassing safeguards.</p>'+detailList(a.controls.map(x=>link(x.node,x.node.key)+' · '+e(x.node.label)))+'</section></div>'+local+ill.activityPanel(a)+
      '<h3>What moves into or out of this activity</h3><p class="om-caption">Use explicit people, material and information transfers to distinguish a handover from a work sequence. They are prescribed connections, not timed journeys.</p>'+flow+
      '<div class="odna-family-grid two"><section class="odna-family">'+familyHead("risk")+'<h4>Risk context</h4><p class="om-caption">Risks explicitly linked through the activity’s listed controls:</p>'+detailList(cr)+'<p class="om-caption">Risks explicitly linked to the overall process (not automatically to this step):</p>'+detailList(risks)+'</section><section class="odna-family">'+familyHead("value")+'<h4>Process objectives</h4>'+detailList(objectives)+'<p class="om-caption">These explain the intended value of the process, not a quantified loss due to this wait.</p></section></div></section>';
  }
  function learning(v,c,s){
    const improvements=c.improvements.map(x=>x.node);
    const first=s.reasons.find(r=>r.hours>0&&r.reason!=="Not recorded");
    const suggestion=s.validWait&&first?'Review cases carrying the '+e(first.reason)+' reason first, verify the reason with the responsible role, then decide whether a handover, resource or information change is justified.':s.validWait?'Review the original timed visits and complete reason coding where necessary before proposing a change.':'Capture valid arrival, start and finish records for the selected step before estimating the opportunity.';
    return '<section class="om-panel odna-study-block"><h2>5. Learn and decide what to improve</h2><div class="odna-family">'+familyHead("feedback")+'<p>Use the existing CI and MOC records to see what has already been tried and whether a change was verified.</p>'+
      (improvements.length?improvements.map(n=>{const x=n.data;return '<article class="odna-ci"><h4>'+link(n,n.key+' · '+n.label)+'</h4><p><b>Recorded issue:</b> '+e(x.source_ref||"Not stated")+'</p><p><b>Status:</b> '+e(x.stage||"Not stated")+' · <b>Measure:</b> '+e(x.kpi||"Not stated")+'</p><div class="odna-ci-values">'+[['Baseline',x.baseline],['Target',x.target],['Recorded actual',x.actual]].map(([l,value])=>'<div><b>'+e(value!==""&&value!=null?value:"Not recorded")+'</b><small>'+l+'</small></div>').join("")+'</div><p class="om-caption">Verification date: '+e(x.verified||"Not recorded")+' · '+(x.moc_id?'Linked change: '+(ONEModelUI.get().nodes.has('change:'+x.moc_id)?'<a href="'+e(key("change:"+x.moc_id))+'">'+e(x.moc_id)+'</a>':e(x.moc_id)+' (not resolved in this pack)'):'No linked MOC recorded')+'. These are values reported by the CI register, not recalculated from this cohort.</p>'+(x.notes?'<details><summary>Recorded CI notes</summary><p>'+e(x.notes)+'</p></details>':'')+'<a href="#/ci/'+e(n.key)+'">Read the CI record →</a></article>'}).join(""):'<p class="om-empty">No CI item explicitly targets this step in the selected data pack.</p>')+'</div><div class="odna-study-next"><h3>Suggested next investigation</h3><p>'+suggestion+'</p><ol><li>Confirm the reason and its operational impact with the role and original records.</li><li>Agree a measurable target and check the governing requirements and risk before changing work.</li><li>Record the change in the existing CI / MOC system as appropriate.</li><li>Re-run this study for a comparable site, period and revision. Check wait, quality, risk and the relevant outcome together.</li></ol><p class="om-caption">Suggestions are not approved actions. ONE makes the relationship and evidence visible; the responsible operational team decides and verifies the change.</p></div></section>';
  }
  function run(pid,sid){
    const model=ONEModelUI.get(), processList=[...model.nodes.values()].filter(n=>n.type==="process").sort((a,b)=>a.label.localeCompare(b.label));
    if(!processList.length)return go404();
    let process=processList.find(n=>n.key===pid)||processList.find(n=>n.key==="ACE-AIM-PRS-001")||processList[0];
    let step=sid||(process.key==="ACE-AIM-PRS-001"?"S06":""), filter={site:"",revision:"",year:""};
    function resetScope(){const ch=I.choices(D,process.data);filter={site:"",revision:ch.revisions.includes(process.data.revision)?process.data.revision:"",year:""};}
    resetScope();
    page(null,head("ODNA — Investigate an operational problem","Follow the chain from a reported issue to work, resources, information, risk, evidence and improvement.")+'<div class="om-jumps odna-study-back"><a href="#/operating-model">← Operations Map</a></div><div id="odna-study"></div>');
    function draw(){
      const v=I.analyse(model,D,process.key,filter);
      let s=v.rows.find(x=>x.step.id===step)||v.ranked[0]||v.rows[0];
      if(!s){$("#odna-study").innerHTML='<p class="om-empty">This process has no defined work activities. <a href="#/odna-investigate">Choose the default example</a>.</p>';return;}
      step=s.step.id;
      const c=I.context(model,V,process.key,step);
      const ci=c.improvements[0]?.node?.data;
      const pick=(name,label,list,selected,all)=>'<label>'+label+'<select id="odna-study-'+name+'">'+(all?option("",all,selected):"")+list.map(([k,l])=>option(k,l,selected)).join("")+'</select></label>';
      const opts='<div class="odna-study-select">'+pick("process","Process",processList.map(p=>[p.key,p.label]),process.key)+pick("focus","Activity",v.rows.map(r=>[r.step.id,r.step.id+' · '+r.step.name]),step)+pick("site","Site",v.choices.sites.map(x=>[x,x]),filter.site,"All sites")+pick("year","Case opening year",v.choices.years.map(x=>[x,x]),filter.year,"All years")+pick("revision","Case revision",v.choices.revisions.map(x=>[x,x]),filter.revision,"All revisions")+'</div>';
      $("#odna-study").innerHTML='<section class="om-panel odna-study-intro"><div class="om-header"><div><h2>1. Identify the problem</h2><p>Where is work waiting, and what should we investigate before we try to improve it?</p></div><span class="odna-study-pack">'+e(D.pack?.name||D.defaultPack||"Active pack")+(D.pack?.made_by==="simulated"?' · simulated':'')+'</span></div>'+opts+'<div class="odna-study-problem"><h3>Why does work wait before '+e(s.step.name)+'?</h3>'+(ci?.source_ref?'<p><b>Existing reported issue:</b> '+e(ci.source_ref)+' (from an explicitly linked CI record).</p>':'<p>Use the recorded waits to decide whether this activity deserves investigation. No issue is assumed without evidence.</p>')+'</div>'+measureCards(v,s)+'</section>'+waitMap(v,s)+contextPanel(v,c,s)+evidence(v,s,filter)+learning(v,c,s)+typesPanel();
      $("#odna-study-process").onchange=ev=>{process=processList.find(n=>n.key===ev.target.value);step="";resetScope();draw();};
      $("#odna-study-focus").onchange=ev=>{step=ev.target.value;draw();};
      for(const k of ["site","year","revision"])$("#odna-study-"+k).onchange=ev=>{filter[k]=ev.target.value;draw();};
      document.querySelectorAll("[data-study-step]").forEach(b=>b.onclick=()=>{step=b.dataset.studyStep;draw();$("#odna-study-focus").focus();});
    }
    draw();
  }
  route(/^\/odna-investigate(?:\/([^/]+)(?:\/([^/]+))?)?$/,run);
  return {run};
})();
