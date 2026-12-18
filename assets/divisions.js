(function(){
"use strict";
var root=document.getElementById("division-app"),p=window.sridhaPlatform;if(!root)return;
var page=document.body.dataset.division;
function el(tag,txt,cls){var n=document.createElement(tag);if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n;}
function field(form,label,name,kind,required){var wrap=el("label",label,"platform-field");var input=kind==="textarea"?document.createElement("textarea"):document.createElement("input");input.name=name;input.required=!!required;if(kind==="textarea")input.rows=5;wrap.append(input);form.append(wrap);return input;}
function status(txt,bad){var n=document.getElementById("division-status");if(n){n.textContent=txt;n.dataset.error=bad?"true":"false";}}
function shell(title,desc){root.className="platform-wrap";var h=el("h2",title);var d=el("p",desc);var s=el("p","Checking account…","platform-status");s.id="division-status";root.append(h,d,s);var account=el("a","Account / Sign in ↗");account.href="account.html";account.className="platform-account";root.append(account);}
async function start(){if(!p||!p.ready){status("Authentication is not configured. Please contact the site administrator.",true);return;}var user=await p.getUser();if(!user){status("Sign in is required for personal learning and submissions.");return;}status("Signed in as "+user.email);await p.profile(user);if(page==="courses")await courses(user);if(page==="research")await research(user);if(page==="community")await community(user);if(page==="ai")await ai(user);}
async function courses(user){
  var list=el("div",undefined,"platform-list");
  root.append(list);
  var r=await p.client.from("courses").select("id,title,description,subject,level").eq("status","published").order("created_at",{ascending:false});
  if(r.error)throw r.error;
  if(!r.data.length){
    list.append(el("p","No published courses yet. An administrator or editor must publish course content."));
    return;
  }
  for(const course of r.data){
    var card=el("article",undefined,"platform-card");
    card.append(el("h3",course.title),el("p",(course.subject||"General")+" · "+(course.level||"All levels")),el("p",course.description));
    var enrollment=await p.client.from("course_enrollments").select("id,status").eq("course_id",course.id).eq("user_id",user.id).maybeSingle();
    if(enrollment.error)throw enrollment.error;
    if(!enrollment.data){
      const btn=el("button","Enrol");
      btn.type="button";
      btn.addEventListener("click",async function(){
        btn.disabled=true;
        try{
          var x=await p.client.from("course_enrollments").insert({course_id:course.id,user_id:user.id});
          if(x.error)status(x.error.code==="23505"?"You are already enrolled.":x.error.message,true);
          else{status("Enrolment successful.");await courses(user);}
        }catch(e){status(e.message||"Unable to enrol right now.",true);}
        finally{btn.disabled=false;}
      });
      card.append(btn);
    }else{
      card.append(el("p","Enrolled · "+enrollment.data.status));
      const view=el("button","Open lessons");
      view.type="button";
      view.addEventListener("click",async function(){
        view.disabled=true;
        try{
          var lessons=await p.client.from("course_lessons").select("id,title,summary,body,position").eq("course_id",course.id).eq("status","published").order("position");
          if(lessons.error)throw lessons.error;
          var panel=el("div",undefined,"platform-list");
          panel.style.gridTemplateColumns="1fr";
          if(!lessons.data.length){
            panel.append(el("p","No published lessons are available yet."));
          }else{
            var progress={};
            var saved=await p.client.from("lesson_progress").select("lesson_id,status").eq("user_id",user.id).in("lesson_id",lessons.data.map(x=>x.id));
            if(saved.error)throw saved.error;
            saved.data.forEach(x=>{progress[x.lesson_id]=x.status;});
            var completedCount=()=>lessons.data.filter(x=>progress[x.id]==="completed").length;
            var summary=el("p",completedCount()+" of "+lessons.data.length+" lessons completed","platform-status");
            summary.setAttribute("role","status");
            summary.setAttribute("aria-live","polite");
            summary.setAttribute("aria-atomic","true");
            panel.append(summary);
            for(const lesson of lessons.data){
              var lessonCard=el("article",undefined,"platform-card");
              lessonCard.append(el("h3",lesson.position+". "+lesson.title),el("p",lesson.summary),el("p",lesson.body));
              var state=el("p",progress[lesson.id]==="completed"?"Completed":"Not completed","platform-status");
              state.setAttribute("role","status");
              state.setAttribute("aria-atomic","true");
              const done=el("button",progress[lesson.id]==="completed"?"Completed":"Mark lesson complete");
              done.type="button";
              done.disabled=progress[lesson.id]==="completed";
              done.addEventListener("click",async function(){
                done.disabled=true;
                done.textContent="Saving…";
                try{
                  var result=await p.client.from("lesson_progress").upsert({lesson_id:lesson.id,user_id:user.id,status:"completed"},{onConflict:"lesson_id,user_id"});
                  if(result.error)throw result.error;
                  progress[lesson.id]="completed";
                  state.textContent="Completed";
                  done.textContent="Completed";
                  summary.textContent=completedCount()+" of "+lessons.data.length+" lessons completed";
                  status("Lesson progress saved.");
                }catch(e){
                  status(e.message||"Unable to save lesson progress.",true);
                  done.disabled=false;
                  done.textContent="Mark lesson complete";
                }
              });
              lessonCard.append(state,done);
              panel.append(lessonCard);
            }
          }
          var old=card.querySelector(".lesson-panel");
          if(old)old.remove();
          panel.className+=" lesson-panel";
          card.append(panel);
        }catch(e){status(e.message||"Unable to load lesson progress.",true);}
        finally{view.disabled=false;}
      });
      card.append(view);
    }
    list.append(card);
  }
}
async function research(user){var form=el("form",undefined,"platform-form");field(form,"Research title","title","text",true).maxLength=250;field(form,"Abstract (20–10,000 characters)","abstract","textarea",true).minLength=20;field(form,"Research field","field","text",false);field(form,"Methodology","methodology","textarea",false);var links=field(form,"Source URLs (one per line)","source_links","textarea",false);var submit=el("button","Submit for review");submit.type="submit";form.append(submit);form.addEventListener("submit",async function(e){e.preventDefault();submit.disabled=true;var data=Object.fromEntries(new FormData(form));var r=await p.client.from("research_submissions").insert({user_id:user.id,title:data.title.trim(),abstract:data.abstract.trim(),field:data.field.trim(),methodology:data.methodology.trim(),source_links:links.value.split(/\n/).map(x=>x.trim()).filter(Boolean),status:"submitted",submitted_at:new Date().toISOString()});if(r.error)status(r.error.message,true);else{status("Research submission received. It is awaiting human review.");form.reset();await loadMine();}submit.disabled=false;});root.append(form);var mine=el("div",undefined,"platform-list");mine.id="my-research";root.append(el("h3","My submissions"),mine);async function loadMine(){mine.replaceChildren();var r=await p.client.from("research_submissions").select("title,status,created_at").eq("user_id",user.id).order("created_at",{ascending:false});if(r.error){mine.append(el("p",r.error.message));return;}if(!r.data.length)mine.append(el("p","No submissions yet."));r.data.forEach(x=>mine.append(el("article",x.title+" · "+x.status,"platform-card")));}await loadMine();}
async function community(user){var form=el("form",undefined,"platform-form");field(form,"Post title","title","text",true).maxLength=200;field(form,"Share with the community","body","textarea",true).maxLength=10000;field(form,"Topic","topic","text",false).value="general";var b=el("button","Submit post for moderation");b.type="submit";form.append(b);form.addEventListener("submit",async function(e){e.preventDefault();b.disabled=true;var data=Object.fromEntries(new FormData(form));var r=await p.client.from("community_posts").insert({user_id:user.id,title:data.title.trim(),body:data.body.trim(),topic:data.topic.trim()||"general",status:"pending"});if(r.error)status(r.error.message,true);else{status("Post submitted. It will appear publicly after moderator approval.");form.reset();await feed();}b.disabled=false;});root.append(form);var list=el("div",undefined,"platform-list");root.append(el("h3","Community discussions"),list);async function feed(){list.replaceChildren();var r=await p.client.from("community_posts").select("id,title,body,topic,created_at").eq("status","published").order("created_at",{ascending:false}).limit(30);if(r.error){list.append(el("p",r.error.message));return;}if(!r.data.length)list.append(el("p","No public discussions yet. Approved posts will appear here."));r.data.forEach(x=>{var card=el("article",undefined,"platform-card");card.append(el("h3",x.title),el("p",x.topic),el("p",x.body));list.append(card);});}await feed();}
async function ai(user){var form=el("form",undefined,"platform-form");field(form,"Session title","title","text",true).value="My learning session";field(form,"Subject","subject","text",false);field(form,"Your question","question","textarea",true).maxLength=20000;var b=el("button","Save question");b.type="submit";form.append(b);var list=el("div",undefined,"platform-list");root.append(form,el("h3","Saved learning sessions"),list);form.addEventListener("submit",async function(e){e.preventDefault();b.disabled=true;var data=Object.fromEntries(new FormData(form));var s=await p.client.from("ai_learning_sessions").insert({user_id:user.id,title:data.title.trim()||"Learning session",subject:data.subject.trim()}).select("id").single();if(s.error){status(s.error.message,true);b.disabled=false;return;}var m=await p.client.from("ai_learning_messages").insert({session_id:s.data.id,user_id:user.id,role:"user",content:data.question.trim()});if(m.error)status(m.error.message,true);else status("Question saved in your private learning session. AI answers are not active yet; a model provider and secure server endpoint must be connected.");form.reset();await history();b.disabled=false;});async function history(){list.replaceChildren();var r=await p.client.from("ai_learning_sessions").select("id,title,subject,created_at").eq("user_id",user.id).order("created_at",{ascending:false}).limit(20);if(r.error){list.append(el("p",r.error.message));return;}if(!r.data.length)list.append(el("p","Your saved learning sessions will appear here."));r.data.forEach(x=>list.append(el("article",x.title+" · "+(x.subject||"General")+" · "+new Date(x.created_at).toLocaleString(),"platform-card")));}await history();}
shell(page==="courses"?"Course catalogue":page==="research"?"Research submission desk":page==="community"?"Community workspace":"AI learning workspace","A secure, account-based SRIDHA CLASSES feature. Your private records are visible only to you and authorised reviewers.");start().catch(e=>status(e.message||"Unable to load this feature.",true));
})();