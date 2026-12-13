"""Approved-source metadata mobilizer. Never crawls arbitrary hosts or bypasses access controls."""
import argparse
import ipaddress
import json
import socket
import time
from .worker_security import ephemeral_worker_id, redact_text
from .worker_telemetry import heartbeat, mark_stopped, recover_if_due
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime


MAX_BYTES = 5 * 1024 * 1024
USER_AGENT = "SRIDHA-Classes-KnowledgeBot/1.0 (+source-policy-respecting; contact site administrator)"

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def _validate_url(url, allowed_host):
    parsed=urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Only HTTPS source URLs are permitted")
    host=parsed.hostname.rstrip(".").lower()
    expected=allowed_host.rstrip(".").lower()
    if host != expected:
        raise ValueError("URL host does not match the approved source host")
    if parsed.username or parsed.password:
        raise ValueError("Credentials in source URLs are forbidden")
    try:
        addresses=socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)
    except OSError as exc:
        raise ValueError("Source host DNS resolution failed") from exc
    if not addresses:
        raise ValueError("Source host has no DNS addresses")
    for item in addresses:
        ip=ipaddress.ip_address(item[4][0])
        if not ip.is_global:
            raise ValueError("Source host resolves to a non-public IP address")
    return url

def _fetch(url, allowed_host):
    url=_validate_url(url,allowed_host)
    opener=urllib.request.build_opener(NoRedirect)
    request=urllib.request.Request(url,headers={"User-Agent":USER_AGENT,"Accept":"application/rss+xml, application/atom+xml, application/xml, application/json, text/xml"})
    try:
        with opener.open(request,timeout=20) as response:
            final_url=response.geturl()
            _validate_url(final_url,allowed_host)
            raw=response.read(MAX_BYTES+1)
            if len(raw)>MAX_BYTES:
                raise ValueError("Source response exceeds 5 MB safety limit")
            return raw,response.headers.get("Content-Type","")
    except urllib.error.HTTPError as exc:
        if 300 <= exc.code < 400:
            raise ValueError("Redirect refused; register the final HTTPS URL explicitly") from exc
        raise

def _local(tag):
    return tag.rsplit("}",1)[-1].lower()

def _rss_items(raw):
    root=ET.fromstring(raw)
    entries=[]
    for node in root.iter():
        if _local(node.tag) not in ("item","entry"):
            continue
        fields={}
        for child in list(node):
            key=_local(child.tag)
            value=(child.text or "").strip()
            if key=="link" and not value:
                value=child.attrib.get("href","")
            if key not in fields and value:
                fields[key]=value
        title=fields.get("title")
        link=fields.get("link") or fields.get("id") or fields.get("guid")
        if title and link:
            entries.append({"title":title[:500],"url":link,"description":fields.get("description") or fields.get("summary") or fields.get("content",""),"external_id":fields.get("guid") or fields.get("id") or link,"published":fields.get("pubdate") or fields.get("published") or fields.get("updated"),"author":fields.get("author") or fields.get("creator")})
    return entries

def _sitemap_items(raw):
    root=ET.fromstring(raw)
    out=[]
    for node in root.iter():
        if _local(node.tag)=="url":
            values={_local(ch.tag):(ch.text or "").strip() for ch in list(node)}
            loc=values.get("loc")
            if loc:
                out.append({"title":loc.rsplit("/",1)[-1] or loc,"url":loc,"external_id":loc,"published":values.get("lastmod"),"description":""})
        if _local(node.tag)=="sitemap":
            values={_local(ch.tag):(ch.text or "").strip() for ch in list(node)}
            loc=values.get("loc")
            if loc:
                out.append({"title":"Sitemap entry","url":loc,"external_id":loc,"description":"Nested sitemap reference"})
    return out

def _api_items(raw):
    data=json.loads(raw.decode("utf-8"))
    if isinstance(data,dict):
        data=data.get("items",data.get("results",data.get("data",[])))
    if not isinstance(data,list):
        raise ValueError("JSON source must provide an items/results/data array")
    out=[]
    for item in data[:500]:
        if not isinstance(item,dict): continue
        url=item.get("url") or item.get("link") or item.get("canonical_url")
        title=item.get("title") or item.get("name")
        if title and url:
            out.append({"title":str(title)[:500],"url":str(url),"external_id":str(item.get("id") or url),"description":str(item.get("description") or item.get("summary") or "")[:5000],"published":item.get("published") or item.get("date"),"author":item.get("author")})
    return out

def discover(source):
    method=source["collection_method"]
    raw,content_type=_fetch(source["base_url"],source["allowed_host"])
    if method=="rss":
        items=_rss_items(raw)
    elif method=="sitemap":
        items=_sitemap_items(raw)
    elif method in ("api","open_access_metadata"):
        items=_api_items(raw)
    else:
        raise ValueError("Unsupported automated collection method")
    results=[]
    for item in items[:500]:
        url=urllib.parse.urljoin(source["base_url"],item["url"])
        _validate_url(url,source["allowed_host"])
        item["url"]=url
        results.append(item)
    return results

def process_one(client,worker_name):
    claimed=client.rpc("claim_next_mobilization_job",{"worker_name":worker_name}).execute().data or []
    if not claimed:
        return False
    job=claimed[0]
    job_id=str(job["job_id"])
    heartbeat(client,worker_name,"mobilization","busy",job_id=job_id)
    try:
        source={k:job[k] for k in ("source_id","source_name","base_url","allowed_host","collection_method","rights_policy","rate_limit_seconds")}
        items=discover(source)
        submitted=0
        for item in items:
            url=item["url"]
            rights="unknown"
            mode="metadata_only"
            metadata={"published":item.get("published"),"author":item.get("author"),"collection_method":source["collection_method"],"rights_policy":source["rights_policy"],"source_name":source["source_name"]}
            row={"source_id":source["source_id"],"mobilization_job_id":job_id,"canonical_url":url,"external_id":str(item.get("external_id") or url)[:1000],"title":item["title"],"description":item.get("description","")[:5000],"metadata":metadata,"rights_status":rights,"collection_mode":mode,"status":"awaiting_info_manager"}
            client.table("harvested_items").upsert(row,on_conflict="source_id,external_id").execute()
            submitted+=1
        now=datetime.now(timezone.utc)
        client.table("mobilization_jobs").update({"status":"completed","items_discovered":len(items),"items_submitted":submitted,"completed_at":now.isoformat(),"error_detail":[]}).eq("id",job_id).execute()
        interval=1440
        try:
            source_row=client.table("source_catalog").select("collection_interval_minutes").eq("id",source["source_id"]).single().execute().data
            interval=int(source_row.get("collection_interval_minutes") or interval)
        except Exception:
            pass
        client.table("source_catalog").update({"last_checked_at":now.isoformat(),"next_run_at":(now+timedelta(minutes=interval)).isoformat()}).eq("id",source["source_id"]).execute()
        time.sleep(max(1,int(source["rate_limit_seconds"])))
    except Exception as exc:
        now=datetime.now(timezone.utc)
        attempt=int(job.get("attempt_count") or 1)
        maximum=int(job.get("max_attempts") or 3)
        retry=attempt<maximum
        delay=min(3600,60*(2**(attempt-1)))
        client.table("mobilization_jobs").update({"status":"queued" if retry else "failed","error_detail":[{"type":type(exc).__name__,"message":redact_text(exc,1000),"attempt":attempt}],"next_attempt_at":(now+timedelta(seconds=delay)).isoformat() if retry else None,"completed_at":None if retry else now.isoformat()}).eq("id",job_id).execute()
    heartbeat(client,worker_name,"mobilization","idle")
    return True

def main():
    parser=argparse.ArgumentParser(description="SRIDHA CLASSES approved-source mobilization worker")
    parser.add_argument("--poll-seconds",type=float,default=10)
    parser.add_argument("--once",action="store_true")
    parser.add_argument("--worker-name",default=ephemeral_worker_id("mobilizer"))
    args=parser.parse_args()
    from .security import admin_client
    client=admin_client()
    heartbeat(client,args.worker_name,"mobilization","starting")
    try:
        while True:
            recover_if_due(client)
            heartbeat(client,args.worker_name,"mobilization","idle")
            client.rpc("enqueue_due_mobilization_jobs",{}).execute()
            worked=process_one(client,args.worker_name)
            if args.once: break
            if not worked: time.sleep(max(2,args.poll_seconds))
    finally:
        mark_stopped(client,args.worker_name,"mobilization")

if __name__=="__main__":
    main()
