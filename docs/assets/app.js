/* Public-safe local demo. No network calls, external libraries, or private records. */
"use strict";
const D=window.DEMO_DATA, view=document.querySelector("#view"), title=document.querySelector("#page-title"), sub=document.querySelector("#page-sub");
let tab="overview", filter="", domain="All domains", critical="All fields", selection="", routeIndex=0;
const allDomains=[...new Set(D.catalogue.map(x=>x.domain))].sort();
const esc=x=>String(x??"").replace(/[&<>"']/g, a=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[a]));
const pill=x=>'<span class="pill '+esc(String(x).toLowerCase())+'">'+esc(x)+'</span>';
const table=(headers,rows)=>'<div class="table-wrap"><table><thead><tr>'+headers.map(h=>'<th scope="col">'+esc(h)+'</th>').join("")+'</tr></thead><tbody>'+ (rows.length?rows.map(r=>'<tr>'+r.map(cell=>'<td>'+cell+'</td>').join("")+'</tr>').join(""):'<tr><td class="empty" colspan="'+headers.length+'">No matching records.</td></tr>')+'</tbody></table></div>';
const text=x=>esc(x);
const has=(x)=>Object.values(x).some(v=>String(v).toLowerCase().includes(filter.toLowerCase()));
const domainFilter=x=>domain==="All domains"||x.domain===domain;
function setTab(name){tab=name;filter="";domain="All domains";critical="All fields";selection="";render();}
function toolbar(showDomain=true,showCde=false){
 return '<div class="toolbar"><input id="q" aria-label="Search" placeholder="Search names, definitions, owners…" value="'+esc(filter)+'">'+(showDomain?'<select id="domain" aria-label="Domain">'+["All domains",...allDomains].map(d=>'<option '+(domain===d?"selected":"")+'>'+esc(d)+'</option>').join("")+'</select>':'')+(showCde?'<select id="cde" aria-label="Critical fields">'+["All fields","CDE only","Non-CDE"].map(d=>'<option '+(critical===d?"selected":"")+'>'+esc(d)+'</option>').join("")+'</select>':'')+'<span class="count" id="count"></span></div><div id="results"></div>';
}
function searchBind(update){
 const q=document.querySelector("#q"); if(q)q.addEventListener("input",e=>{filter=e.target.value;update();});
 const d=document.querySelector("#domain"); if(d)d.addEventListener("change",e=>{domain=e.target.value;update();});
 const c=document.querySelector("#cde"); if(c)c.addEventListener("change",e=>{critical=e.target.value;update();});
 update();
}
function setResults(rows,html){document.querySelector("#count").textContent=rows.length+" matching records";document.querySelector("#results").innerHTML=html;}
function gotoButtons(){view.querySelectorAll("[data-goto]").forEach(b=>b.addEventListener("click",()=>setTab(b.dataset.goto)));}
function renderOverview(){
 const cdes=D.dictionary.filter(r=>r.cde==="Yes").length, qs=D.quality.filter(r=>r.result==="PASS").length;
 const metric=(n,label,note)=>'<div class="card"><strong>'+esc(label)+'</strong><div class="metric">'+n+'</div><small>'+esc(note)+'</small></div>';
 const counts=allDomains.map(d=>[d,D.catalogue.filter(x=>x.domain===d).length]);
 view.innerHTML='<div class="cards">'+metric(D.catalogue.length,"Catalogued assets","12 source tables · 2 views")+metric(D.dictionary.length,"Documented fields","Technical and business metadata")+metric(cdes,"Proposed CDEs","Prioritised data elements")+metric(qs+"/"+D.quality.length,"Passing checks","Synthetic data only")+'</div><div class="two-col"><section class="panel"><h2>Assets by domain</h2>'+counts.map(([d,n])=>'<div class="domain-row"><span>'+esc(d)+'</span><div class="bar"><i style="width:'+n/Math.max(...counts.map(x=>x[1]))*100+'%"></i></div><b>'+n+'</b></div>').join("")+'</section><section class="panel"><h2>Explore the governance artefacts</h2><div class="quick-list">'+[["catalogue","Find a data asset"],["dictionary","Inspect field definitions"],["glossary","Review business terminology"],["lineage","Trace a reporting flow"],["quality","Review validation evidence"]].map(([t,l])=>'<button class="action" data-goto="'+t+'"><span>'+l+'</span><span aria-hidden="true">→</span></button>').join("")+'</div></section></div><section class="panel"><h2>Scope and implementation</h2><p>Metadata across customer, operations, sales and transactions, workforce, products and suppliers. The local demo uses SQLite and Python; the SQL Server, cloud lake, Purview and Power BI pathways are conceptual except for the two locally implemented reporting views.</p></section>';
 gotoButtons();
}
function renderCatalogue(){
 view.innerHTML='<section class="panel"><h2>Search assets</h2>'+toolbar()+'</section>';
 function update(){
 const rows=D.catalogue.filter(x=>has(x)&&domainFilter(x)), selected=D.catalogue.find(x=>x.asset_name===selection);
 let detail="";
 if(selected){
  detail='<div class="detail"><button class="close-btn" aria-label="Close asset detail">×</button><h3>'+esc(selected.asset_name)+'</h3><p>'+esc(selected.business_description)+'</p><div class="detail-grid">'+[['Source',selected.source_system],['Location',selected.physical_location],['Owner',selected.owner_role],['Steward',selected.steward_role],['Classification',selected.classification],['Fields / synthetic rows',selected.field_count+' / '+selected.synthetic_row_count],['Refresh',selected.refresh_frequency],['Metadata status',selected.status],['Criticality',selected.criticality]].map(([a,b])=>'<div><strong>'+esc(a)+'</strong>'+esc(b)+'</div>').join("")+'</div><p><button class="action" id="dict-link">View fields →</button></p></div>';
 }
 setResults(rows,detail+table(["Asset","Domain","Source","Owner / steward","Class","Fields"],rows.map(x=>['<button class="asset-link" data-asset="'+esc(x.asset_name)+'">'+esc(x.asset_name)+'</button><span class="muted">'+esc(x.asset_type)+'</span>',text(x.domain),text(x.source_system),text(x.owner_role)+'<span class="muted">'+text(x.steward_role)+'</span>',pill(x.classification),text(x.field_count)])));
 view.querySelectorAll("[data-asset]").forEach(b=>b.addEventListener("click",()=>{selection=b.dataset.asset;update();}));
 const close=view.querySelector(".close-btn");if(close)close.addEventListener("click",()=>{selection="";update();});
 const link=view.querySelector("#dict-link");if(link)link.addEventListener("click",()=>{const asset=selection;setTab("dictionary");filter=asset;const q=document.querySelector("#q");q.value=asset;q.dispatchEvent(new Event("input"));});
 }
 searchBind(update);
}
function renderDictionary(){
 view.innerHTML='<section class="panel"><h2>Business and technical dictionary</h2>'+toolbar(true,true)+'</section>';
 searchBind(()=>{const rows=D.dictionary.filter(x=>has(x)&&domainFilter(x)&&(critical==="All fields"||(critical==="CDE only"?x.cde==="Yes":x.cde==="No")));
 setResults(rows,table(["Asset / field","Type / key","Definition","Classification","CDE","Validation / reference"],rows.map(x=>[text(x.asset_name)+'<span class="muted"><code>'+text(x.field_name)+'</code></span>',text(x.data_type)+'<span class="muted">'+text(x.key||"—")+" · "+text(x.nullable)+'</span>',text(x.business_definition),pill(x.classification),x.cde==="Yes"?pill("Yes"):"No",text(x.validation_rule)+(x.references?'<span class="muted">'+text(x.references)+'</span>':"")])));
 });
}
function renderGlossary(){
 view.innerHTML='<section class="panel"><h2>Business terminology</h2>'+toolbar(false)+'</section>';
 searchBind(()=>{const rows=D.glossary.filter(has);setResults(rows,table(["Term","Definition","Domain","Owner","Linked attribute"],rows.map(x=>[text(x.term),text(x.definition),text(x.domain),text(x.owner_role),'<code>'+text(x.linked_asset)+'</code>'])));});
}
const routes=[
 {label:"Consumption",nodes:["meter","lake","warehouse","pbi"],ids:["L02","L07","L08"]},
 {label:"Posted sales",nodes:["erp","lake","warehouse","pbi"],ids:["L04","L07","L09"],note:"CRM contracts also supply the join key."},
 {label:"Customer",nodes:["crm","lake","warehouse"],ids:["L01","L07"]},
 {label:"Operations",nodes:["ops","lake","warehouse"],ids:["L03","L07"]},
 {label:"Workforce",nodes:["hr","lake","warehouse"],ids:["L05","L07"]},
 {label:"Reference files",nodes:["excel","lake","warehouse"],ids:["L06","L07"]},
 {label:"Governance",nodes:["warehouse","purview","sharepoint"],ids:["L10","L12"]},
 {label:"Report metadata",nodes:["pbi","purview","sharepoint"],ids:["L11","L12"]}
];
const system=id=>D.systems.find(n=>n.id===id);
function renderLineage(){
 const route=routes[routeIndex], flow=route.nodes.map(id=>system(id));
 view.innerHTML='<section class="panel"><h2>System-to-system lineage</h2><p class="muted">Select a business path; arrows indicate proposed direction. Metadata links are not data transfers.</p><div class="route-options">'+routes.map((r,i)=>'<button class="route-btn '+(i===routeIndex?"active":"")+'" data-route="'+i+'">'+esc(r.label)+'</button>').join("")+'</div><div class="route">'+flow.map((n,i)=> (i?'<span class="arrow" aria-hidden="true">→</span>':'')+'<div class="node"><small>'+text(n.layer)+'</small><b>'+text(n.name)+'</b><div class="purpose">'+text(n.purpose)+'</div></div>').join("")+'</div>'+(route.note?'<p class="muted">'+text(route.note)+'</p>':'')+route.ids.map(id=>D.lineage.find(l=>l.lineage_id===id)).map(l=>'<div class="flow-step"><span class="route-label">'+text(system(l.source).name)+' → '+text(system(l.target).name)+'</span><div>'+text(l.payload)+'</div><div class="muted">'+text(l.transformation)+' · '+text(l.evidence_status)+'</div></div>').join("")+'</section><section class="panel"><h2>Business process lineage</h2>'+table(["Process","Input","Activity","Output / consumer","Owner"],D.business.map(x=>[text(x.process),text(x.input),text(x.activity),text(x.output)+'<span class="muted">'+text(x.consumer)+'</span>',text(x.owner)]))+'</section><section class="panel"><h2>Reporting source-to-target mapping</h2>'+table(["Source","Target","Transformation"],D.mapping.map(x=>['<code>'+text(x.source)+'</code>','<code>'+text(x.target)+'</code>',text(x.rule)]))+'</section>';
 view.querySelectorAll("[data-route]").forEach(b=>b.addEventListener("click",()=>{routeIndex=Number(b.dataset.route);renderLineage();}));
}
function renderQuality(){
 view.innerHTML='<section class="panel"><h2>Latest synthetic quality checks</h2><p class="muted">Results generated by Python and SQL against the included synthetic database. They do not measure client data quality.</p>'+table(["Rule","Asset","Description","Exceptions","Threshold","Result"],D.quality.map(r=>[text(r.rule_id),text(r.asset),text(r.description),text(r.exceptions),text(r.max_exceptions),pill(r.result)]))+'</section>';
}
const pages={overview:["Metadata workspace","Discover governed information across six business domains.",renderOverview],catalogue:["Data catalogue","Find assets, source systems, owners and stewardship information.",renderCatalogue],dictionary:["Data dictionary","Search technical fields, definitions, classification and criticality.",renderDictionary],glossary:["Business glossary","Explore common business terms and mapped assets.",renderGlossary],lineage:["Data lineage","Trace business processes, system flows and reporting transformations.",renderLineage],quality:["Data quality","Review repeatable validation on the synthetic database.",renderQuality]};
function render(){
 const p=pages[tab];title.textContent=p[0];sub.textContent=p[1];document.querySelectorAll(".nav-item").forEach(b=>{b.classList.toggle("selected",b.dataset.tab===tab);b.setAttribute("aria-current",b.dataset.tab===tab?"page":"false");});p[2]();
}
document.querySelectorAll(".nav-item").forEach(b=>b.addEventListener("click",()=>setTab(b.dataset.tab)));render();
