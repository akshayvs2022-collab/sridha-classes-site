"""Deterministic InfoManager specialist processors. Outputs are drafts; no team can publish."""
import argparse
import hashlib
import re
import time
import uuid
from datetime import datetime, timezone
from .worker_security import redact_text
from .worker_telemetry import new_worker_id, heartbeat, mark_stopped, recover_if_due


TEAMS=("deduplication","classification","metadata","rights_provenance","quality_review","database_structuring")
DOMAIN_KEYWORDS={
 "mathematics":("mathematics","math","algebra","calculus","geometry","theorem","equation","number theory","statistics","गणित","बीजगणित","ज्यामिति","कलन","सांख्यिकी"),
 "natural-sciences":("physics","chemistry","biology","astronomy","experiment","molecule","species","भौतिकी","रसायन","जीवविज्ञान","खगोल","प्रयोग"),
 "technology-computing":("computer","software","artificial intelligence","machine learning","algorithm","robotics","cybersecurity","कंप्यूटर","सॉफ्टवेयर","कृत्रिम बुद्धिमत्ता","मशीन लर्निंग","एल्गोरिदम","रोबोटिक्स"),
 "history-civilizations":("history","civilization","archaeology","ancient","medieval","empire","historical","इतिहास","सभ्यता","पुरातत्व","प्राचीन","मध्यकालीन","साम्राज्य"),
 "philosophy-ethics":("philosophy","ethics","epistemology","metaphysics","logic","दर्शन","नैतिकता","तर्कशास्त्र"),
 "languages-literature":("literature","language","linguistics","poetry","novel","translation","साहित्य","भाषा","भाषाविज्ञान","कविता","उपन्यास","अनुवाद"),
 "geography-environment":("geography","climate","ecology","biodiversity","environment","sustainability","भूगोल","जलवायु","पारिस्थितिकी","जैव विविधता","पर्यावरण"),
 "economics-society":("economics","economy","society","politics","law","international relations","policy","अर्थशास्त्र","अर्थव्यवस्था","समाज","राजनीति","कानून","अंतरराष्ट्रीय संबंध"),
 "arts-culture":("art","music","design","architecture","film","culture","कला","संगीत","डिजाइन","वास्तुकला","सिनेमा","संस्कृति"),
 "health-life-sciences":("health","medicine","public health","anatomy","physiology","epidemiology","स्वास्थ्य","चिकित्सा","जन स्वास्थ्य","शरीर रचना","शरीर क्रिया"),
 "research-discovery":("research","study","journal","paper","dataset","scientific method","अनुसंधान","शोध","अध्ययन","शोधपत्र","वैज्ञानिक विधि"),
 "learning-education":("education","learning","teaching","pedagogy","assessment","curriculum","exam","शिक्षा","अधिगम","सीखना","शिक्षण","पाठ्यक्रम","परीक्षा")
}
def classify_text(text):
    text=norm(text).casefold()
    scores={domain:sum(1 for term in terms if (bool(re.search(r"(?<![a-z])"+re.escape(term.casefold())+r"(?![a-z])",text)) if re.fullmatch(r"[a-z][a-z ]*",term.casefold()) else term.casefold() in text)) for domain,terms in DOMAIN_KEYWORDS.items()}
    ranked=sorted(scores.items(),key=lambda item:(-item[1],item[0]))
    top=ranked[0]
    total=sum(scores.values())
    confidence=round(top[1]/max(1,total),3)
    second=ranked[1][1] if len(ranked)>1 else 0
    # Rule-based evidence is a suggestion, not a semantic fact-check.
    accepted=top[1]>=1 and (top[1]-second)>=1 and confidence>=0.5
    return {"domain_id":top[0] if accepted else None,"confidence":confidence,"method":"bilingual_keyword_evidence_v2","needs_human_review":not accepted,"scores":scores,"alternatives":[{"domain_id":d,"score":s} for d,s in ranked[:3]]}

def now(): return datetime.now(timezone.utc).isoformat()
def norm(value): return re.sub(r"\s+"," ",(value or "")).strip()
def stable_hash(item):
    return hashlib.sha256(norm(item.get("content_text") or item.get("description") or item.get("title")).lower().encode("utf-8")).hexdigest()

def process_task(client,team,task):
    item_id=task["harvested_item_id"]
    title=norm(task.get("title"))
    description=norm(task.get("description"))
    body=norm(task.get("content_text"))
    metadata=task.get("metadata") or {}
    output={}
    status="completed"
    notes=None

    if team=="deduplication":
        digest=task.get("content_sha256") or stable_hash(task)
        duplicate=None
        if task.get("canonical_url"):
            matches=client.table("harvested_items").select("id").eq("canonical_url",task["canonical_url"]).neq("id",item_id).limit(1).execute().data or []
            duplicate=matches[0] if matches else None
        if duplicate is None and digest:
            matches=client.table("harvested_items").select("id").eq("content_sha256",digest).neq("id",item_id).limit(1).execute().data or []
            duplicate=matches[0] if matches else None
        output={"content_sha256":digest,"duplicate_of":duplicate["id"] if duplicate else None}
        client.table("harvested_items").update({"status":"duplicate" if duplicate else "processing","content_sha256":digest}).eq("id",item_id).execute()
        if duplicate:
            status="completed"

    elif team=="classification":
        output=classify_text(title+" "+description+" "+body)
        if output["needs_human_review"]:
            status="needs_human_review"
            notes="Classification evidence is ambiguous or insufficient; human classification required."

    elif team=="metadata":
        language="und"
        text=title+" "+description
        if re.search(r"[\u0900-\u097F]",text): language="hi"
        elif re.search(r"[A-Za-z]",text): language="en"
        summary=description[:700] if description else title[:300]
        output={"normalized_title":title[:300],"summary":summary,"language":language,"canonical_url":task.get("canonical_url"),"metadata":metadata}

    elif team=="rights_provenance":
        rights=task.get("rights_status") or "unknown"
        license_name=task.get("license")
        output={"rights_status":rights,"license":license_name,"source_url":task.get("canonical_url"),"source_metadata":metadata,"content_ingestion_allowed":rights in ("public_domain","open_license","permission_granted") and task.get("collection_mode")=="full_text_authorized"}
        if rights in ("unknown","all_rights_reserved") and body:
            output["full_text_action"]="exclude_from_record_content"
            notes="Rights are not established for full-text reuse; preserve metadata only and request human review."

    elif team=="quality_review":
        missing=[]
        if len(title)<3: missing.append("title_missing_or_too_short")
        if not task.get("canonical_url"): missing.append("source_url_missing")
        if (task.get("rights_status") or "unknown")=="unknown": missing.append("rights_unknown")
        duplicate_task=client.table("info_tasks").select("output").eq("info_job_id",task["info_job_id"]).eq("team_name","deduplication").maybe_single().execute().data or {}
        duplicate=(duplicate_task.get("output") or {}).get("duplicate_of")
        if duplicate: missing.append("duplicate_item")
        classification_task=client.table("info_tasks").select("status,output").eq("info_job_id",task["info_job_id"]).eq("team_name","classification").maybe_single().execute().data or {}
        if classification_task.get("status")!="completed" or (classification_task.get("output") or {}).get("needs_human_review"):
            missing.append("classification_requires_human_review")
        failed=[x.get("team_name") for x in (client.table("info_tasks").select("team_name,status").eq("info_job_id",task["info_job_id"]).execute().data or []) if x.get("status")=="failed"]
        if failed: missing.append("specialist_failed:"+",".join(failed))
        output={"checks":["title","source_provenance","rights_status","duplicate_status","classification_evidence","specialist_completion"],"issues":missing,"quality":"needs_human_review" if missing else "metadata_ready"}
        if missing:
            status="needs_human_review"; notes="Quality gate requires human attention: "+", ".join(missing)

    elif team=="database_structuring":
        tasks=client.table("info_tasks").select("team_name,status,output").eq("info_job_id",task["info_job_id"]).execute().data or []
        required={x["team_name"]:x for x in tasks if x["team_name"]!="database_structuring"}
        if len(required)!=5 or any(x.get("status") not in ("completed","needs_human_review") for x in required.values()):
            status="failed"; notes="Prerequisite specialist tasks are incomplete."
        else:
            dedup=(required.get("deduplication") or {}).get("output") or {}
            if dedup.get("duplicate_of"):
                status="skipped"; notes="Duplicate item is not inserted as a new knowledge record."
            else:
                classification=(required.get("classification") or {}).get("output") or {}
                meta=(required.get("metadata") or {}).get("output") or {}
                rights=(required.get("rights_provenance") or {}).get("output") or {}
                quality=(required.get("quality_review") or {}).get("output") or {}
                domain=classification.get("domain_id") or "unclassified"
                if domain not in DOMAIN_KEYWORDS and domain!="unclassified": domain="unclassified"
                rid="harvest-"+item_id.replace("-","")
                allowed=rights.get("content_ingestion_allowed",False)
                record_content=(body if allowed else "")
                source_row=client.table("sources").insert({
                    "source_type":"other","title":title[:300] or "Untitled source",
                    "source_url":task.get("canonical_url"),"citation":task.get("canonical_url"),
                    "rights_status":rights.get("rights_status","unknown"),"license":rights.get("license")
                }).execute().data
                source_id=source_row[0]["id"] if source_row else None
                record={
                    "id":rid,"title":(meta.get("normalized_title") or title or "Untitled knowledge item")[:300],
                    "summary":meta.get("summary") or "","domain_id":domain,"content_type":"other",
                    "language":meta.get("language") or "und","content":record_content,
                    "source_id":source_id,"review_status":"unreviewed","publication_status":"draft",
                    "tags":["mobilized","metadata-only" if not allowed else "authorized-full-text"],
                    "record_version":1
                }
                client.table("knowledge_records").upsert(record,on_conflict="id").execute()
                output={"knowledge_record_id":rid,"domain_id":domain,"content_stored":bool(record_content),"publication_status":"draft","review_status":"unreviewed","quality_gate":quality.get("quality","needs_human_review")}
                client.table("harvested_items").update({"status":"needs_review" if quality.get("quality")!="metadata_ready" else "accepted"}).eq("id",item_id).execute()
    return status,output,notes

def process_one(client,team,worker_id=None):
    worker_id=worker_id or new_worker_id("info-"+team)
    claimed=client.rpc("claim_next_info_task",{"p_team_name":team}).execute().data or []
    if not claimed:
        heartbeat(client,worker_id,"infomanager","idle",team_name=team)
        return False
    task=claimed[0]
    heartbeat(client,worker_id,"infomanager","busy",team_name=team,task_id=task.get("task_id"),job_id=task.get("info_job_id"))
    try:
        status,output,notes=process_task(client,team,task)
        client.table("info_tasks").update({"status":status,"output":output,"notes":notes,"completed_at":now()}).eq("id",task["task_id"]).execute()
        remaining=client.table("info_tasks").select("team_name,status").eq("info_job_id",task["info_job_id"]).execute().data or []
        terminal=("completed","needs_human_review","rejected","failed","skipped")
        if all(x["status"] in terminal for x in remaining):
            final_status="needs_human_review" if any(x["status"] in ("needs_human_review","failed") for x in remaining) else "completed"
            client.table("info_jobs").update({"status":final_status,"completed_at":now(),"result_report":{"tasks":remaining}}).eq("id",task["info_job_id"]).execute()
    except Exception as exc:
        # Claiming increments attempt_count in the database. Requeue only while
        # the bounded task retry budget remains; otherwise stop for human review.
        attempt_row=client.table("info_tasks").select("attempt_count,max_attempts").eq("id",task["task_id"]).maybe_single().execute().data or {}
        attempts=int(attempt_row.get("attempt_count") or 1)
        max_attempts=int(attempt_row.get("max_attempts") or 3)
        retry=attempts < max_attempts
        client.table("info_tasks").update({
            "status":"queued" if retry else "failed",
            "notes":f"{type(exc).__name__}: {redact_text(exc,900)}",
            "completed_at":None if retry else now(),
            "started_at":None if retry else task.get("started_at")
        }).eq("id",task["task_id"]).execute()
        client.table("info_jobs").update({"status":"processing" if retry else "needs_human_review","completed_at":None if retry else now(),"error_detail":[{"team":team,"error":redact_text(exc,900),"attempt":attempts,"retrying":retry}]}).eq("id",task["info_job_id"]).execute()
        remaining=client.table("info_tasks").select("team_name,status").eq("info_job_id",task["info_job_id"]).execute().data or []
        terminal=("completed","needs_human_review","rejected","failed","skipped")
        if all(x["status"] in terminal for x in remaining):
            client.table("info_jobs").update({"status":"needs_human_review","completed_at":now(),"result_report":{"tasks":remaining}}).eq("id",task["info_job_id"]).execute()
    heartbeat(client,worker_id,"infomanager","idle",team_name=team)
    return True

def main():
    parser=argparse.ArgumentParser(description="SRIDHA CLASSES InfoManager specialist worker")
    parser.add_argument("--team",choices=TEAMS,required=True)
    parser.add_argument("--poll-seconds",type=float,default=5)
    parser.add_argument("--once",action="store_true")
    args=parser.parse_args()
    from .security import admin_client
    client=admin_client()
    worker_id=new_worker_id("info-"+args.team)
    heartbeat(client,worker_id,"infomanager","starting",team_name=args.team)
    try:
        while True:
            recover_if_due(client)
            worked=process_one(client,args.team,worker_id)
            if args.once: break
            if not worked: time.sleep(max(1,args.poll_seconds))
    finally:
        mark_stopped(client,worker_id,"infomanager",team_name=args.team)

if __name__=="__main__": main()
