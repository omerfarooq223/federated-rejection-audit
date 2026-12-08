"""WP0 command recorder. Does not alter accepted source."""
import datetime, json, pathlib, subprocess, sys, time
root=pathlib.Path(__file__).resolve().parents[2]
label=sys.argv[1]; command=sys.argv[2:]
log=root/'research_docs/evidence'/f'{label}.log'; log.parent.mkdir(parents=True,exist_ok=True)
if log.exists(): raise FileExistsError(log)
start=datetime.datetime.now(datetime.timezone.utc).isoformat(); t=time.monotonic()
with log.open('w') as f:
    p=subprocess.run(command,cwd=root,stdout=f,stderr=subprocess.STDOUT)
record=dict(start_utc=start,command=command,cwd=str(root),exit_code=p.returncode,wall_seconds=time.monotonic()-t,log=str(log.relative_to(root)))
with (root/'research_docs/evidence/commands.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
print(json.dumps(record)); print(log.read_text()[-18000:]);sys.exit(p.returncode)
