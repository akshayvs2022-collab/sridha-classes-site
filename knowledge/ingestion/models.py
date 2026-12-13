from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import hashlib, uuid
from pathlib import Path
from typing import Any

def utc_now(): return datetime.now(timezone.utc).isoformat()
def sha256_file(path: Path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()
@dataclass
class IngestionJob:
    job_id: str=field(default_factory=lambda:str(uuid.uuid4()))
    created_at: str=field(default_factory=utc_now)
    status: str="queued"
    source_file: str=""
    source_sha256: str=""
    units_total: int=0
    units_extracted: int=0
    errors: list[dict[str,Any]]=field(default_factory=list)
    output_file: str|None=None
    def to_dict(self): return asdict(self)
