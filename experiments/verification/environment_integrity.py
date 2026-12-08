"""Verify every hashed installed distribution RECORD entry, retain mismatches."""
import base64,csv,hashlib,importlib.metadata as md,io,json,platform,sys
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False);rows=[];bad=[]
for d in md.distributions():
    count=0;missing=[];mismatch=[]
    for f,h,size in csv.reader(io.StringIO(d.read_text('RECORD') or '')):
        if not h:continue
        path=d.locate_file(f)
        if not path.exists():missing.append(f);continue
        alg,value=h.split('=',1);actual=base64.urlsafe_b64encode(hashlib.new(alg,path.read_bytes()).digest()).decode().rstrip('=');count+=1
        if actual!=value:mismatch.append(f)
    rows.append(dict(name=d.metadata['Name'],version=d.version,hashed_entries=count,missing=missing,mismatches=mismatch))
    if missing or mismatch:bad.append(rows[-1])
result=dict(python=sys.version,platform=platform.platform(),executable=sys.executable,distributions=rows,integrity_pass=not bad,discrepancies=bad)
(out/'manifest.json').write_text(json.dumps(result,indent=2));print(json.dumps(dict(integrity_pass=not bad,packages=len(rows),hashed_entries=sum(r['hashed_entries'] for r in rows),discrepancies=bad),indent=2))
if bad:sys.exit(1)
