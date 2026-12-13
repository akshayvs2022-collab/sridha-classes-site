import argparse,json
from .pipeline import ingest_file

def main():
 p=argparse.ArgumentParser(description="SRIDHA CLASSES Document Intelligence Engine")
 p.add_argument("source"); p.add_argument("--output",default="knowledge-output"); p.add_argument("--workers",type=int,default=None); p.add_argument("--ocr",action="store_true")
 a=p.parse_args(); result=ingest_file(a.source,a.output,a.workers,a.ocr)
 print(json.dumps({"job":result["job"],"quality":result["quality"]},ensure_ascii=False,indent=2)); print("Draft saved:",result["job"]["output_file"])
if __name__=="__main__": main()
