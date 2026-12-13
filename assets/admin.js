(function(){
"use strict";
var cfg=window.SRIDHA_ADMIN_CONFIG||{};
var $=function(id){return document.getElementById(id)};
var client=null,session=null;
function show(id,on){$(id).hidden=!on}
function message(id,text,error){var el=$(id);el.textContent=text||"";el.classList.toggle("error",!!error)}
function cell(value){var td=document.createElement("td");td.textContent=value===null||value===undefined||value===""?"—":String(value);return td}
function row(target,values){var tr=document.createElement("tr");values.forEach(function(v){tr.appendChild(cell(v))});$(target).appendChild(tr)}
function empty(target,count,text){$(target).replaceChildren();row(target,Array(count).fill(text));$(target).querySelector("td").colSpan=count}
function date(v){if(!v)return "—";var d=new Date(v);return Number.isNaN(d.getTime())?String(v):d.toLocaleString()}
function stats(target,groups){var root=$(target);root.replaceChildren();groups.forEach(function(g){var box=document.createElement("div");box.className="stat";var strong=document.createElement("strong");strong.textContent=String(g.value??0);var span=document.createElement("span");span.textContent=g.label;box.append(strong,span);root.appendChild(box)})}
function configured(){return !!(cfg.SUPABASE_URL&&cfg.SUPABASE_ANON_KEY&&window.supabase&&window.supabase.createClient)}
function api(path,options){if(!cfg.API_BASE_URL)throw new Error("Supabase login is connected, but the Knowledge API has not been deployed yet.");options=options||{};options.headers=Object.assign({Authorization:"Bearer "+session.access_token,Accept:"application/json"},options.headers||{});return fetch(cfg.API_BASE_URL.replace(/\/$/,"")+path,options).then(async function(r){var data=await r.json().catch(function(){return {}});if(!r.ok)throw new Error(data.detail||("API request failed ("+r.status+")"));return data})}
async function loadDashboard(){
 if(!cfg.API_BASE_URL){message("dashboard-message","Admin login is connected to Supabase. The live Knowledge API is not deployed yet; operational data will appear after backend deployment.");return}
 message("dashboard-message","Loading dashboard…");
 try{
  var data=await Promise.all([api("/api/v1/admin/observability/overview"),api("/api/v1/admin/observability/records?limit=50"),api("/api/v1/admin/observability/activity?limit=50"),api("/api/v1/admin/observability/workers")]);
  var o=data[0],r=data[1],a=data[2],w=data[3];
  empty("workers-body",7,"No worker heartbeats yet");
  w.items.forEach(function(x){row("workers-body",[x.worker_id,x.worker_type,x.team_name,x.status,(x.current_task_id||"—")+" / "+(x.current_job_id||"—"),date(x.last_seen_at),x.status==="stopped"?"Stopped":(x.stale?"Stale":"Recent")])});
  if(!w.items.length)empty("workers-body",7,"No worker heartbeats yet");
  stats("document-stats",[{label:"Queued",value:o.documents.queued},{label:"Processing",value:o.documents.processing},{label:"Failed",value:o.documents.failed}]);
  stats("mobilization-stats",[{label:"Queued",value:o.mobilization.queued},{label:"Processing",value:o.mobilization.processing},{label:"Failed",value:o.mobilization.failed}]);
  stats("info-stats",[{label:"Queued",value:o.infomanager.queued},{label:"Processing",value:o.infomanager.processing},{label:"Needs human review",value:o.infomanager.needs_human_review},{label:"Failed",value:o.infomanager.failed}]);
  stats("record-stats",[{label:"Draft",value:o.records.draft},{label:"Published",value:o.records.published}]);
  empty("sources-body",6,"No registered sources");r.registered_sources.forEach(function(x){row("sources-body",[x.name,x.source_kind,x.collection_method,x.rights_policy,x.enabled?"Enabled":"Disabled",date(x.next_run_at)])});if(!r.registered_sources.length)empty("sources-body",6,"No registered sources");
  empty("items-body",6,"No collected items");r.collected_items.forEach(function(x){row("items-body",[x.title,x.source_id,x.rights_status,x.collection_mode,x.status,date(x.created_at)])});if(!r.collected_items.length)empty("items-body",6,"No collected items");
  empty("records-body",6,"No knowledge records");r.knowledge_records.forEach(function(x){row("records-body",[x.title,x.domain_id,x.language,x.review_status,x.publication_status,date(x.created_at)])});if(!r.knowledge_records.length)empty("records-body",6,"No knowledge records");
  empty("activity-body",5,"No activity recorded");a.items.forEach(function(x){row("activity-body",[date(x.created_at),x.event_type,x.summary,x.actor_kind,x.entity_table+" / "+(x.entity_id||"—")])});if(!a.items.length)empty("activity-body",5,"No activity recorded");
  message("dashboard-message","Dashboard updated · "+new Date().toLocaleTimeString());
 }catch(e){message("dashboard-message",e.message+" — check API deployment, migrations and admin role.",true)}
}
function signedIn(s){session=s;show("login-panel",!s);show("dashboard",!!s);show("logout-btn",!!s);$("session-label").textContent=s?"Authenticated session":"Not signed in";if(s)loadDashboard()}
document.addEventListener("DOMContentLoaded",function(){
 if(!configured()){show("setup-notice",true);$("login-message").textContent="Supabase Auth configuration is missing.";return}
 client=window.supabase.createClient(cfg.SUPABASE_URL,cfg.SUPABASE_ANON_KEY,{auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:true}});
 client.auth.getSession().then(function(x){signedIn(x.data.session)});
 client.auth.onAuthStateChange(function(_event,s){signedIn(s)});
 $("login-form").addEventListener("submit",async function(e){e.preventDefault();var btn=this.querySelector("button");btn.disabled=true;message("login-message","Signing in…");try{var result=await client.auth.signInWithPassword({email:$("email").value.trim(),password:$("password").value});if(result.error)throw result.error;signedIn(result.data.session);message("login-message","")}catch(err){message("login-message",err.message||"Sign-in failed",true)}finally{btn.disabled=false}});
 $("logout-btn").addEventListener("click",async function(){await client.auth.signOut();signedIn(null)});
 $("recover-btn").addEventListener("click",async function(){var btn=this;if(!window.confirm("Recover jobs whose workers have had no heartbeat for at least 15 minutes? Active jobs will not be touched."))return;btn.disabled=true;message("dashboard-message","Checking stale jobs and recovering eligible work…");try{var result=await api("/api/v1/admin/observability/recover-stale",{method:"POST"});message("dashboard-message","Recovery complete: "+JSON.stringify(result.recovery));await loadDashboard()}catch(err){message("dashboard-message",err.message,true)}finally{btn.disabled=false}});
 $("refresh-btn").addEventListener("click",loadDashboard);
});
})();