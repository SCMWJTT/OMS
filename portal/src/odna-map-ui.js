/* Interactive ODNA operations atlas: the topology is stable across evidence modes. */
const ODNAMapUI=(()=>{
  const M=window.ODNAMap, O=window.ONEOperatingModel, V=window.ODNAIllustrations, S=window.ODNAInvestigation;
  const e=esc, theme=D.diagramTheme, catalogue=D.odnaTypes;
  const families=Object.fromEntries(catalogue.families.map(f=>[f.id,f]));
  const colors=theme.odna.familyColors;
  const model=()=>ONEModelUI.get(), source=src=>ONEModelUI.sourceLink(src,"Source");
  const link=id=>"#/odna-map/"+encodeURIComponent(id);
  const detailLink=id=>"#/operating-model/"+encodeURIComponent(id);
  const opt=(v,l,s)=>'<option value="'+e(v)+'"'+(v===s?' selected':'')+'>'+e(l)+'</option>';
  const button=(id,label,active=false)=>'<button type="button" data-map-action="'+e(id)+'" class="odm-toggle'+(active?' on':'')+'" aria-pressed="'+active+'">'+e(label)+'</button>';
  const family=n=>M.familyOf(catalogue,n.type);
  const icon=n=>ico(n.type==="step"?(n.data.icon||"mo.process"):n.type==="process"?"mo.process":families[family(n)].icon,27,{tip:false});
  const rule=k=>theme.odna.connections[k]||theme.odna.connections.unknown;
  const flowKinds=["sequence","branch","information","people","material","financial","utility","context","unknown"];
  const kindOf=t=>flowKinds.includes(t.kind)?t.kind:"unknown";
  const trim=(v,n=48)=>String(v||"").length>n?String(v).slice(0,n-1)+"…":String(v||"");
  const fmt=n=>Number(n).toLocaleString(undefined,{maximumFractionDigits:2});
  function shape(n){return n.type==="step"&&n.data.type==="xor"?" decision":n.type==="step"&&["start","end"].includes(n.data.type)?" terminal":"";}
  function placeColumns(columns,opts={}){
    const w=opts.w||212,h=opts.h||96,xgap=opts.xgap||65,ygap=opts.ygap||28,pad=26,top=64;
    const maxRows=Math.max(1,...columns.map(c=>c.nodes.length));
    const height=top+maxRows*(h+ygap)-ygap+36,width=2*pad+columns.length*w+Math.max(0,columns.length-1)*xgap;
    const positions=new Map(),labels=[];
    columns.forEach((c,i)=>{
      const x=pad+i*(w+xgap);labels.push({x,y:15,w,name:c.label||""});
      const off=opts.center?(maxRows-c.nodes.length)*(h+ygap)/2:0;
      c.nodes.forEach((n,j)=>positions.set(n.id,{node:n,x,y:top+off+j*(h+ygap),w,h}));
    });return {positions,labels,width,height};
  }
  function relationLayout(view){
    const w=226,h=86,pad=22,gap=18,top=60,cols=[[],[]];
    const sides={work:0,resources:0,information:0,risk:1,value:1,feedback:1};
    view.groups.forEach(g=>cols[sides[g.id]??0].push(g));
    const count=groups=>groups.reduce((sum,g)=>sum+38+g.peers.length*(h+gap)+12,0);
    const height=Math.max(280,top+Math.max(count(cols[0]),count(cols[1]))+15),width=830;
    const positions=new Map(),labels=[],edges=[];
    cols.forEach((gs,col)=>{let y=top;const x=col===0?pad:width-pad-w;
      gs.forEach(g=>{labels.push({x,y:y-28,w,name:g.label+" · "+g.peers.length+"/"+g.total});y+=10;
        for(const peer of g.peers){positions.set(peer.node.id,{node:peer.node,x,y,w,h,summary:peer.edges.map(t=>t.relation+(t.detail?" · "+t.detail:"")).join(" · ")});edges.push(...peer.edges);y+=h+gap;}
        y+=25;
      });
    });
    const centerW=240,centerH=128,cy=Math.min(height/2-centerH/2,Math.max(95,(Math.min(count(cols[0])||height,count(cols[1])||height))/2));
    positions.set(view.focus.id,{node:view.focus,x:(width-centerW)/2,y:cy,w:centerW,h:centerH,central:true});
    return {positions,edges,labels,width,height};
  }
  function pathFor(a,b,offset=0){
    if(a.x===b.x){const down=b.y>a.y,x=a.x+a.w/2+offset,y0=down?a.y+a.h:b.y+b.h,y1=down?b.y:a.y;
      if(down)return {d:"M "+x+" "+(y0+1)+" C "+(x+offset)+" "+(y0+22)+" "+(x+offset)+" "+(y1-22)+" "+x+" "+(y1-5),mx:x+8,my:(y0+y1)/2};
      const ax=a.x+a.w+1,bx=b.x+b.w+5,ay=a.y+a.h/2,by=b.y+b.h/2,cx=ax+25+Math.abs(offset);
      return {d:"M "+ax+" "+ay+" C "+cx+" "+ay+" "+cx+" "+by+" "+bx+" "+by,mx:cx,my:(ay+by)/2};
    }
    const right=b.x>a.x,x0=right?a.x+a.w+1:a.x-1,x1=right?b.x-6:b.x+b.w+6;
    const y0=a.y+a.h/2+offset,y1=b.y+b.h/2+offset,mid=(x0+x1)/2;
    return {d:"M "+x0+" "+y0+" C "+mid+" "+y0+" "+mid+" "+y1+" "+x1+" "+y1,mx:mid,my:(y0+y1)/2};
  }
  function observations(rows,metric,id){return rows.filter(r=>r.odna_id===id&&(!metric||M.metricKey(r)===metric));}
  function observationChip(rows,metric,id){
    if(!metric)return "";const r=observations(rows,metric,id);
    if(!r.length)return "";return '<span class="odm-observation">'+e(r.length===1?fmt(r[0].value)+" "+r[0].unit:r.length+" records")+'</span>';
  }
  function nodeCard(p,state,rows){
    const n=p.node,f=family(n),selected=state.selected===n.id,central=p.central||n.id===state.root&&state.view==="interfaces";
    return '<button type="button" class="odm-node'+shape(n)+(selected?' selected':'')+(central?' central':'')+'" style="left:'+p.x+'px;top:'+p.y+'px;width:'+p.w+'px;height:'+p.h+'px;--family:'+colors[f]+'" data-map-node="'+e(n.id)+'" title="'+e(n.label)+'" aria-pressed="'+selected+'"><div class="odm-node-top">'+icon(n)+'<span><small>'+e(n.type==="step"?n.key.split("/").pop()+" · "+(n.data.type==="xor"?"Decision":"Activity"):O.TYPES[n.type]||n.type)+'</small><b>'+e(n.label)+'</b></span></div>'+(p.summary?'<span class="odm-node-relation">'+e(trim(p.summary,58))+'</span>':'')+observationChip(rows,state.metric,n.id)+'</button>';
  }
  function renderGraph(layout,edges,state,rows){
    const edgeMap=new Map(),pairs=new Map();
    for(const t of edges){if(!layout.positions.has(t.from)||!layout.positions.has(t.to)||t.from===t.to)continue;
      const key=[t.from,t.to].sort().join("\0");if(!pairs.has(key))pairs.set(key,[]);pairs.get(key).push(t);
    }
    const markers=flowKinds.map(k=>'<marker id="odm-arrow-'+k+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="'+rule(k).colour+'"/></marker>').join("");
    let svg='<defs>'+markers+'</defs>',edgeIdx=0;
    for(const stack of pairs.values())for(const [idx,t] of stack.entries()){
      const k=kindOf(t),r=rule(k),a=layout.positions.get(t.from),b=layout.positions.get(t.to),offset=(idx-(stack.length-1)/2)*16;
      const p=pathFor(a,b,offset),id="edge-"+(++edgeIdx),c=r.colour,transfer=!!(t.source?.field==="flows"||t.transfer);
      const focused=t.from===state.selected||t.to===state.selected||state.edge===id;
      const dash=r.line==="dashed"?' stroke-dasharray="7 5"':r.line==="dotted"?' stroke-dasharray="2 5"':"";
      const opacity=state.selected&&!focused&&state.view!=="interfaces"?".43":".9";
      const overlay=observations(rows,state.metric,t.id),raw=t.carries||t.detail||t.relation||r.label;
      edgeMap.set(id,t);
      svg+='<g data-map-edge="'+id+'" class="odm-edge"><title>'+e(r.label+" · "+raw)+'</title><path d="'+p.d+'" stroke="'+c+'" stroke-width="'+(focused?3:2)+'" fill="none" opacity="'+opacity+'"'+dash+' marker-end="url(#odm-arrow-'+k+')"/><path d="'+p.d+'" stroke="transparent" stroke-width="17" fill="none" class="odm-edge-hit"/>';
      if(state.play&&transfer)svg+='<circle class="odm-motion" r="4.3" fill="'+c+'" stroke="#fff" stroke-width="1.2"><animateMotion dur="'+(k==="people"?"2.8":k==="material"?"3.4":"2.3")+'s" repeatCount="indefinite" path="'+p.d+'"/></circle>';
      if((state.view==="interfaces"&&edges.length<=10)||overlay.length){const label=overlay.length===1?fmt(overlay[0].value)+" "+overlay[0].unit:overlay.length>1?overlay.length+" observations":trim(raw,34),lw=Math.min(205,Math.max(60,label.length*6.2+16)),cx=Math.max(lw/2+3,Math.min(layout.width-lw/2-3,p.mx)),cy=p.my+(idx%2?-11:11);
        svg+='<rect x="'+(cx-lw/2)+'" y="'+(cy-11)+'" width="'+lw+'" height="22" rx="6" fill="#fff" stroke="'+c+'" stroke-opacity=".3" pointer-events="none"/><text x="'+cx+'" y="'+(cy+4)+'" text-anchor="middle" fill="'+c+'" font-size="10.5" font-weight="600" pointer-events="none">'+e(label)+'</text>';}
      svg+='</g>';
    }
    const zoom=state.zoom||1;
    const html='<div class="odm-scroll" id="odm-scroll"><div class="odm-space" style="width:'+layout.width*zoom+'px;height:'+layout.height*zoom+'px"><div class="odm-canvas" style="width:'+layout.width+'px;height:'+layout.height+'px;transform:scale('+zoom+')"><svg class="odm-edges" width="'+layout.width+'" height="'+layout.height+'" viewBox="0 0 '+layout.width+' '+layout.height+'" aria-label="Directional operational connections">'+svg+'</svg>'+layout.labels.map(l=>'<div class="odm-column-label" style="left:'+l.x+'px;top:'+l.y+'px;width:'+l.w+'px">'+e(l.name)+'</div>').join("")+[...layout.positions.values()].map(p=>nodeCard(p,state,rows)).join("")+'</div></div></div>';
    return {html,edgeMap};
  }
  function graphFor(m,state){
    const pid=state.process,root=m.nodes.get(state.root);
    if(state.view==="relationships"){const v=M.connections(m,catalogue,state.root,state.lens,state.references,state.limit);if(!v)return null;const layout=relationLayout(v);return {...layout,edges:layout.edges,description:v.shown+" of "+v.total+" connected elements displayed · direct links only",connectionView:v};}
    if(state.view==="activities"){
      const v=M.activities(m,pid,state.lens);if(!v)return null;
      const columns=v.stages.map((s,i)=>({label:s.name,nodes:v.nodes.filter(n=>n.level===i).map(x=>x.node)}));
      return {...placeColumns(columns,{w:210,h:111,xgap:58,ygap:31}),edges:v.edges,description:"Declared workflow, decisions and transfers · "+v.nodes.length+" mapped activities / interfaces"};
    }
    const v=M.interfaces(m,pid,state.depth,state.lens);if(!v)return null;
    const levels=[...new Set(v.nodes.map(n=>n.level))].sort((a,b)=>a-b);
    const columns=levels.map(l=>({label:l===0?"Selected process":Math.abs(l)+" connection level"+(Math.abs(l)>1?"s":""),nodes:v.nodes.filter(n=>n.level===l).map(n=>n.node)}));
    if(state.depth===99)columns[columns.length-1].label="Other / connected processes";
    return {...placeColumns(columns,{w:225,h:102,xgap:77,ygap:40,center:true}),edges:v.edges,description:v.edges.length+" declared cross-process interfaces in this view · "+v.total+" across company"};
  }
  function listObs(rows,state,id){
    const list=observations(rows,state.metric,id);
    if(!list.length)return '<p class="om-caption">No observation for this element and selected measure.</p>';
    return list.slice(0,12).map(r=>'<div class="odm-evidence"><strong>'+e(fmt(r.value)+" "+r.unit)+'</strong><small>'+e(r.metric+" · "+r.kind)+'</small><span>'+e(r.period_start+" → "+r.period_end)+'</span><span>'+e(r.basis)+'</span><small>'+e(r.source)+'</small></div>').join("")+(list.length>12?'<p class="om-caption">Showing 12 of '+list.length+' records; no aggregation applied.</p>':"");
  }
  function inspector(m,state,graph,edgeMap,rows){
    const t=state.edge?edgeMap.get(state.edge):null,n=m.nodes.get(state.selected)||m.nodes.get(state.root);
    if(t){
      const actualFrom=m.nodes.get(t.actualFrom||t.from),actualTo=m.nodes.get(t.actualTo||t.to),title=t.carries||t.detail||t.relation||rule(kindOf(t)).label;
      return '<div class="odm-inspector-content"><div class="odm-kicker">Selected connection · '+e(rule(kindOf(t)).label)+'</div><h2>'+e(title)+'</h2><small class="odm-id">'+e(t.id)+'</small><dl><dt>From</dt><dd><button data-map-focus="'+e(actualFrom.id)+'">'+e(actualFrom.label)+'</button></dd><dt>To</dt><dd><button data-map-focus="'+e(actualTo.id)+'">'+e(actualTo.label)+'</button></dd></dl>'+source(t.source)+(state.overlay!=="model"?'<h3>Observation overlay</h3>'+listObs(rows,state,t.id):"")+'<p class="om-caption">Direction and payload are declared in the source. Movement animation is illustrative, not measured speed or real-time activity.</p></div>';
    }
    if(!n)return "";
    const f=family(n),p=M.processOf(n),v=M.connections(m,catalogue,n.id,state.lens,state.references,4);
    const feature=families[f].types.find(t=>t.id===n.type)?.features||"";
    const s=n.type==="step"?n.data:null;
    const flowLinks=graph.edges.filter(x=>x.from===n.id||x.to===n.id);
    const mapButtons=(p?'<button data-map-action="open-activities" class="btn small primary">Activity map →</button>':"")+'<button data-map-action="explore" class="btn small">Explore connections →</button>';
    const sample=(x)=>Array.isArray(x)&&x.length?'<ul>'+x.map(v=>'<li>'+e(v)+'</li>').join("")+'</ul>':'<p class="om-caption">Not stated.</p>';
    return '<div class="odm-inspector-content"><div class="odm-kicker" style="color:'+colors[f]+'">'+e(O.TYPES[n.type]||n.type)+'</div><div class="odm-inspector-title">'+icon(n)+'<h2>'+e(n.label)+'</h2></div><small class="odm-id">'+e(n.id)+'</small>'+source(n.source)+'<div class="odm-inspector-actions">'+mapButtons+'<a class="btn small" href="'+e(detailLink(n.id))+'">Source explorer ↗</a></div>'+
      (state.overlay!=="model"?'<h3>Observation overlay</h3>'+listObs(rows,state,n.id):"")+
      (s?'<h3>Inputs & outputs</h3><div class="odm-io"><div><b>Requires</b>'+sample(s.inputs)+'</div><div><b>Produces</b>'+sample(s.outputs)+'</div></div>':"")+
      (flowLinks.length?'<h3>Connections on this map</h3><div class="odm-link-list">'+flowLinks.slice(0,16).map(t=>{const key=[...edgeMap].find(([id,x])=>x===t)?.[0];const other=m.nodes.get(t.from===n.id?t.to:t.from);return key?'<button data-map-edge="'+key+'" style="--edge:'+rule(kindOf(t)).colour+'"><small>'+e(rule(kindOf(t)).label)+' · '+(t.from===n.id?'outgoing':'incoming')+'</small><b>'+e(trim(t.carries||t.detail||t.relation||other?.label,85))+'</b></button>':"";}).join("")+'</div>':"")+
      '<h3>Operational connections</h3><div class="odm-neighbours">'+(v.total?v.groups.map(g=>'<details '+(g.id==="risk"||g.id==="resources"?'open':'')+'><summary>'+e(g.label)+' <b>'+g.total+'</b></summary>'+g.peers.map(x=>'<button data-map-focus="'+e(x.node.id)+'"><small>'+e(x.edges.map(t=>t.relation).join(" · "))+'</small>'+e(x.node.label)+'</button>').join("")+'</details>').join(""):'<p class="om-caption">No documented links in this perspective. Try all connections or include reference registers.</p>')+'</div><details class="odm-type"><summary>Type features</summary><p>'+e(feature)+'</p></details></div>';
  }
  function download(name,content,type="text/plain"){
    const a=document.createElement("a"),u=URL.createObjectURL(new Blob([content],{type}));a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1500);
  }
  async function zipLibrary(){
    if(window.JSZip)return window.JSZip;
    const load=src=>new Promise((resolve,reject)=>{const script=document.createElement("script");script.src=src;script.onload=resolve;script.onerror=()=>reject(Error("Spreadsheet reader could not load."));document.head.appendChild(script);});
    try{await load("vendor/jszip.min.js");}catch{await load("https://cdn.jsdelivr.net/npm/jszip@3.10.1/dist/jszip.min.js");}return window.JSZip;
  }
  async function readXlsx(file){
    const Z=await zipLibrary(),zip=await Z.loadAsync(await file.arrayBuffer()),xml=async name=>{
      const f=zip.file(name);if(!f)throw Error("Missing spreadsheet component "+name);
      if(f._data?.uncompressedSize>10*1024*1024)throw Error("Workbook component too large");
      const raw=await f.async("string");if(raw.length>10*1024*1024)throw Error("Workbook component too large");
      const doc=new DOMParser().parseFromString(raw,"application/xml");if(doc.getElementsByTagName("parsererror").length)throw Error("Invalid spreadsheet XML");return doc;};
    const all=(doc,local)=>[...doc.getElementsByTagNameNS("*",local)],wb=await xml("xl/workbook.xml"),sheet=all(wb,"sheet").find(s=>s.getAttribute("name")==="Observations");
    if(!sheet)throw Error("Use a worksheet named Observations.");
    const rid=sheet.getAttributeNS("http://schemas.openxmlformats.org/officeDocument/2006/relationships","id")||sheet.getAttribute("r:id"),rels=await xml("xl/_rels/workbook.xml.rels"),rel=all(rels,"Relationship").find(r=>r.getAttribute("Id")===rid);
    const addr=rel?.getAttribute("Target")||"",path=addr.startsWith("/")?addr.slice(1):"xl/"+addr;
    if(!/^xl\/worksheets\/[a-zA-Z0-9_-]+\.xml$/.test(path))throw Error("Unsupported worksheet path.");
    const shared=zip.file("xl/sharedStrings.xml")?all(await xml("xl/sharedStrings.xml"),"si").map(si=>all(si,"t").map(t=>t.textContent).join("")):[];
    const doc=await xml(path);
    if(all(doc,"f").length)throw Error("Formula cells are not supported; paste values into the template.");
    const rows=all(doc,"row").map(row=>{
      const result=[];for(const c of all(row,"c")){
        const addr=c.getAttribute("r")||"",m=addr.match(/^([A-Z]{1,2})\d+$/);if(!m)throw Error("Unsupported cell address");
        let col=0;for(const k of m[1])col=col*26+k.charCodeAt(0)-64;if(col>30)throw Error("Unexpected worksheet columns");
        const t=c.getAttribute("t"),v=all(c,"v")[0]?.textContent||"";
        result[col-1]=t==="s"?shared[+v]??"":t==="inlineStr"?all(c,"t").map(n=>n.textContent).join(""):v;
      }return result;});
    return M.tableRows(rows);
  }
  async function xlsx(rows){
    const Z=await zipLibrary(),z=new Z(),xml=s=>String(s??"").replace(/[&<>"']/g,ch=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&apos;"}[ch])),ns="http://schemas.openxmlformats.org/spreadsheetml/2006/main",relNS="http://schemas.openxmlformats.org/package/2006/relationships",office="http://schemas.openxmlformats.org/officeDocument/2006/relationships";
    const row=[M.FIELDS,...rows.map(r=>M.FIELDS.map(k=>r[k]??""))].map((r,i)=>'<row r="'+(i+1)+'">'+r.map((cell,j)=>'<c r="'+String.fromCharCode(65+j)+(i+1)+'" t="inlineStr"><is><t xml:space="preserve">'+xml(cell)+'</t></is></c>').join("")+'</row>').join("");
    z.file("[Content_Types].xml",'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>');
    z.file("_rels/.rels",'<Relationships xmlns="'+relNS+'"><Relationship Id="rId1" Type="'+office+'/officeDocument" Target="xl/workbook.xml"/></Relationships>');
    z.file("xl/workbook.xml",'<workbook xmlns="'+ns+'" xmlns:r="'+office+'"><sheets><sheet name="Observations" sheetId="1" r:id="rId1"/></sheets></workbook>');
    z.file("xl/_rels/workbook.xml.rels",'<Relationships xmlns="'+relNS+'"><Relationship Id="rId1" Type="'+office+'/worksheet" Target="worksheets/sheet1.xml"/></Relationships>');
    z.file("xl/worksheets/sheet1.xml",'<worksheet xmlns="'+ns+'"><cols>'+M.FIELDS.map((f,i)=>'<col min="'+(i+1)+'" max="'+(i+1)+'" width="'+(f==="odna_id"?42:f==="source"||f==="basis"?55:18)+'" customWidth="1"/>').join("")+'</cols><sheetData>'+row+'</sheetData></worksheet>');
    return z.generateAsync({type:"arraybuffer"});
  }
  function run(id){
    const m=model(),processes=[...m.nodes.values()].filter(n=>n.type==="process").sort((a,b)=>a.label.localeCompare(b.label));
    if(!processes.length)return go404();
    const requested=id&&M.isModelNode(m.nodes.get(id))&&m.nodes.get(id),fallback=processes.find(n=>n.key==="ACE-AIM-PRS-001")||processes[0],initial=requested||fallback;
    const state={view:requested&&requested.type!=="process"?"relationships":"interfaces",process:M.processOf(initial)||fallback.key,root:initial.id,selected:initial.id,edge:"",lens:"all",references:false,depth:2,limit:3,play:false,zoom:.8,overlay:"model",metric:"",imported:[],demo:null,history:[],notice:""};
    let currentGraph,currentEdges=new Map();
    page(null,head("ODNA — Operational atlas","Explore the documented system. Trace work, information and resources across the business, then add operational observations.")+'<div class="odm-top-links"><a href="#/operating-model">Source explorer</a><a href="#/odna-investigate">Operational investigation</a></div><div id="odna-atlas"></div>');
    const root=()=>$("#odna-atlas");
    const getDemo=()=>state.demo||(state.demo=M.validateRows(m,M.demoRows(m,D,S)).rows);
    const getRows=()=>state.overlay==="demo"?getDemo():state.overlay==="file"?state.imported:[];
    const sample=()=>{const rows=getDemo(),ids=new Set(currentGraph?[...currentGraph.positions.keys(),...currentGraph.edges.map(x=>x.id)]:[]),related=rows.filter(r=>ids.has(r.odna_id));return [...(related.length?related:rows)].sort((a,b)=>Number(b.source.startsWith("Illustrative"))-Number(a.source.startsWith("Illustrative"))).slice(0,8);};
    function draw(resetScroll=false){
      const saved=$("#odm-scroll"),scrollX=resetScroll?0:saved?.scrollLeft||0,scrollY=resetScroll?0:saved?.scrollTop||0;
      const rows=getRows(),metrics=[...new Map(rows.map(r=>[M.metricKey(r),r])).entries()].sort((a,b)=>a[1].metric.localeCompare(b[1].metric));
      if(state.overlay==="model")state.metric="";else if(!metrics.some(([k])=>k===state.metric))state.metric=metrics.find(([k,r])=>r.metric==="Recorded visits")?.[0]||metrics[0]?.[0]||"";
      currentGraph=graphFor(m,state);if(!currentGraph)return go404();
      const rendered=renderGraph(currentGraph,currentGraph.edges,state,rows);currentEdges=rendered.edgeMap;
      const kinds=[...new Set(currentGraph.edges.map(kindOf))];
      const lens=M.lensFor(state.lens),empty=currentGraph.edges.length===0;
      const notes=state.view==="interfaces"?"Each line is an explicit handover between source processes. Select a process to examine its context or open its activities.":state.view==="activities"?"Stage placement follows the process file; arrows distinguish the sequence and explicit transfers.": "Focus a connected element to move through the model. Links are direct source assertions, not inferred dependencies.";
      root().innerHTML='<section class="odm-toolbar"><div class="odm-mode"><div class="odm-kicker">Map scope</div><div class="odm-controls">'+button("interfaces","Process interfaces",state.view==="interfaces")+button("activities","Activity map",state.view==="activities")+button("relationships","Element relationships",state.view==="relationships")+'</div></div><div class="odm-mode"><div class="odm-kicker">Evidence layer</div><div class="odm-controls">'+button("model","Documented model",state.overlay==="model")+button("demo","Demo observations",state.overlay==="demo")+button("file","Imported data",state.overlay==="file")+'</div></div></section>'+
        '<section class="odm-config"><label>Process<select id="odm-process">'+processes.map(n=>opt(n.key,n.label,state.process)).join("")+'</select></label><label>Perspective<select id="odm-lens">'+M.LENSES.map(v=>opt(v.id,v.label,state.lens)).join("")+'</select></label>'+(state.view==="interfaces"?'<label>Connections<select id="odm-depth">'+[[1,"Direct interfaces"],[2,"Two connection levels"],[3,"Three connection levels"],[99,"All mapped processes"]].map(([v,l])=>opt(String(v),l,String(state.depth))).join("")+'</select></label>':state.view==="relationships"?'<label>Element display<select id="odm-limit">'+[[3,"3 per type family"],[6,"6 per type family"],[12,"12 per type family"]].map(([v,l])=>opt(String(v),l,String(state.limit))).join("")+'</select></label>':'')+'<label>Zoom<select id="odm-zoom">'+[.65,.8,1,1.15].map(v=>opt(String(v),Math.round(v*100)+"%",String(state.zoom))).join("")+'</select></label>'+
        '<label class="odm-check"><input type="checkbox" id="odm-refs" '+(state.references?'checked':'')+'>Include reference registers</label></section>'+
        '<div class="odm-search"><label>Find any operational element <input type="search" id="odm-find" placeholder="Search name or ID (e.g. corrosion, C-AIM-004)"></label><div id="odm-search-results" class="odm-search-results"></div></div>'+
        (state.overlay!=="model"?'<section class="odm-data"><div><b>'+e(state.overlay==="demo"?"Demo evidence · selected pack + illustrative transfer scenario":"Imported evidence · browser session only")+'</b><p class="om-caption">'+(state.overlay==="demo"?"Pack measurements use source timestamps; example quantities, costs and control checks are explicitly assumed and labelled simulated. These are not live operating data.":"No data is uploaded to a server. Validated observations do not create new elements or connections.")+'</p></div><label>Measurement<select id="odm-metric">'+(metrics.length?metrics.map(([k,r])=>opt(k,r.metric+" · "+r.unit+" · "+r.kind,state.metric)).join(""):opt("","No observations",""))+'</select></label></section>':'')+
        '<details class="odm-import" '+(state.overlay==="file"?'open':'')+'><summary>Import observations or download templates</summary><div class="odm-import-actions"><label class="btn small">Choose CSV, XLSX or JSON<input type="file" id="odm-file" accept=".csv,.xlsx,.json" aria-label="Choose observation file"></label><button data-map-action="csv" class="btn small">Example CSV</button><button data-map-action="xlsx" class="btn small">Example XLSX</button><button data-map-action="json" class="btn small">Example JSON</button></div><p class="om-caption">Use existing ODNA IDs (select an element for its ID), explicit units, dates, data kind, source and basis. Transfer IDs require the matching process revision. XLSX requires an Observations sheet and text dates (YYYY-MM-DD), no formulas. Import is local and session-only.</p><div id="odm-notice" role="status">'+e(state.notice)+'</div></details>'+
        '<section class="odm-workspace"><div class="odm-diagram"><div class="odm-map-header"><div><h2>'+e(state.view==="relationships"?m.nodes.get(state.root).label:m.nodes.get("process:"+state.process).label)+'</h2><p>'+e(currentGraph.description)+'</p></div><div class="odm-controls">'+(state.history.length?'<button type="button" data-map-action="back" class="odm-toggle">← Back</button>':'')+button("play",state.play?"Pause transfer motion":"Animate transfers",state.play)+'</div></div><div class="odm-legend">'+kinds.map(k=>'<span><i style="--line:'+rule(k).colour+';--stroke:'+(rule(k).line==="double"?"solid":rule(k).line)+'"></i>'+e(rule(k).label)+'</span>').join("")+'</div>'+(empty?'<p class="odm-empty">No explicit connections in this view or perspective. Try another perspective or include reference registers.</p>':'')+rendered.html+'<div class="odm-map-note"><p>'+e(notes)+'</p><p>'+ (state.play?'Motion illustrates declared direction only; speed, frequency and amount are not inferred.':'Select an element or connector to inspect its source.')+'</p></div></div><aside class="odm-inspector" id="odm-inspector">'+inspector(m,state,currentGraph,currentEdges,rows)+'</aside></section>'+
        '<p class="odm-foot">Model source: controlled documents and process definitions'+(state.references?' plus selected reference-register relationships':'')+'. Operational instance records are not used to construct this topology. Absence of an explicit link does not establish a missing operational dependency.</p>';
      if($("#odm-scroll")){$("#odm-scroll").scrollLeft=scrollX;$("#odm-scroll").scrollTop=scrollY;}
      const field=(id,fn)=>{const n=$("#"+id);if(n)n.onchange=fn;};
      field("odm-process",ev=>{state.process=ev.target.value;state.root=state.selected="process:"+state.process;state.edge="";draw(true);});
      field("odm-lens",ev=>{state.lens=ev.target.value;state.edge="";if(["risk","value","feedback"].includes(state.lens)){state.view="relationships";state.root=state.selected;}else if(["resources","work"].includes(state.lens)&&state.view==="interfaces"){state.view="activities";state.root="process:"+state.process;}draw(true);});
      field("odm-depth",ev=>{state.depth=+ev.target.value;state.edge="";draw(true);});
      field("odm-limit",ev=>{state.limit=+ev.target.value;state.edge="";draw(true);});
      field("odm-zoom",ev=>{state.zoom=+ev.target.value;draw();});
      field("odm-refs",ev=>{state.references=ev.target.checked;state.edge="";draw();});
      field("odm-metric",ev=>{state.metric=ev.target.value;draw();});
      field("odm-file",async ev=>{
        const file=ev.target.files?.[0];if(!file)return;try{
          if(file.size>5*1024*1024)throw Error("File exceeds 5 MB.");
          let rows;if(/\.xlsx$/i.test(file.name))rows=await readXlsx(file);else if(/\.csv$/i.test(file.name))rows=M.parseCSV(await file.text());else if(/\.json$/i.test(file.name)){const parsed=JSON.parse(await file.text());if(!Array.isArray(parsed)&&parsed?.schema!=="ONE-ODNA-OBS/1")throw Error("JSON requires ONE-ODNA-OBS/1.");rows=parsed.observations||parsed;}else throw Error("Choose CSV, XLSX or JSON.");
          const checked=M.validateRows(m,rows);if(checked.errors.length){state.notice="Import rejected: "+checked.errors.length+" invalid rows. "+checked.errors.slice(0,5).join("; ");}else{state.imported=checked.rows;state.overlay="file";state.metric="";state.notice="Loaded "+checked.rows.length+" observations from "+file.name+" in this browser session.";}
        }catch(err){state.notice="Import rejected: "+err.message;}draw();});
      $("#odm-find").oninput=ev=>{const q=O.normalize(ev.target.value);$("#odm-search-results").innerHTML=q.length<2?"":[...m.nodes.values()].filter(n=>M.isModelNode(n)&&O.normalize(n.label+" "+n.id).includes(q)).slice(0,10).map(n=>'<button data-map-focus="'+e(n.id)+'"><small>'+e(O.TYPES[n.type])+'</small>'+e(trim(n.label,100))+'</button>').join("")||'<p class="om-caption">No match.</p>';};
    }
    function focus(id){const n=m.nodes.get(id);if(!M.isModelNode(n))return;state.history.push({root:state.root,selected:state.selected,process:state.process,view:state.view,lens:state.lens});state.root=state.selected=id;state.edge="";state.view="relationships";state.lens="all";const p=M.processOf(n);if(p)state.process=p;draw(true);}
    root().onclick=async ev=>{
      const a=ev.target.closest("[data-map-action],[data-map-node],[data-map-edge],[data-map-focus]");if(!a||!root().contains(a))return;
      if(a.dataset.mapNode){state.selected=a.dataset.mapNode;state.edge="";draw();return;}
      if(a.dataset.mapEdge){state.edge=a.dataset.mapEdge;$("#odm-inspector").innerHTML=inspector(m,state,currentGraph,currentEdges,getRows());return;}
      if(a.dataset.mapFocus){focus(a.dataset.mapFocus);return;}
      const action=a.dataset.mapAction,selected=m.nodes.get(state.selected);
      if(action==="play"){state.play=!state.play;draw();}
      else if(action==="explore"){focus(state.selected);}
      else if(action==="back"){Object.assign(state,state.history.pop()||{});state.edge="";draw(true);}
      else if(action==="open-activities"){const p=M.processOf(selected);if(p){state.process=p;state.view="activities";state.root="process:"+p;state.lens="all";state.edge="";draw(true);}}
      else if(["interfaces","activities","relationships"].includes(action)){state.view=action;state.edge="";if(action==="relationships")state.root=state.selected;else{state.root="process:"+state.process;state.selected=state.root;state.lens="all";}draw(true);}
      else if(["model","demo","file"].includes(action)){state.overlay=action;state.metric="";draw();}
      else if(["csv","json","xlsx"].includes(action)){try{const rows=sample();if(!rows.length)throw Error("No example evidence available for this pack.");if(action==="csv")download("ONE-ODNA-observations.csv",M.csv(rows),"text/csv;charset=utf-8");else if(action==="json")download("ONE-ODNA-observations.json",JSON.stringify({schema:"ONE-ODNA-OBS/1",observations:rows},null,2),"application/json");else download("ONE-ODNA-observations.xlsx",await xlsx(rows),"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet");state.notice="Example includes "+rows.length+" observations; inspect the kind, basis and source before importing.";}catch(err){state.notice=err.message;}$("#odm-notice").textContent=state.notice;}
    };
    draw(true);
  }
  route(/^\/odna-map(?:\/(.+))?$/,run);
  return {run,graphFor,renderGraph,xlsx,readXlsx};
})();
