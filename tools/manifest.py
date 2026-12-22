"""Refresh checksums after reviewing the models and measurements."""
from pathlib import Path
from hashlib import sha256
root=Path(__file__).resolve().parents[1]
files=sorted(p for p in root.rglob("*") if p.name!="Cover.png" and p.suffix in {'.blend','.csv','.json','.png','.jpg','.gif'}
             and not any(part.startswith('.') or part=="Bike" for part in p.relative_to(root).parts))
(root/'SHA256SUMS').write_text(''.join(sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(root).as_posix()+'\n' for p in files),encoding='utf8')
