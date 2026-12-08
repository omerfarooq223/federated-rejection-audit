import csv,hashlib,json,pathlib,subprocess
r=pathlib.Path(__file__).resolve().parents[2];repo=r/'ASFL-IoT-Research';report={}
original=json.loads((r/'research_docs/evidence/provenance/tracked-sha256.json').read_text())
report['changed_tracked_files']=[x['path'] for x in original if hashlib.sha256((repo/x['path']).read_bytes()).hexdigest()!=x['sha256']]
report['git_status']=subprocess.check_output(['git','-C',str(repo),'status','--porcelain']).decode()
report['head']=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD']).decode().strip()
report['csv_inventory']={}
for p in sorted((repo/'results').glob('*.csv')):
 with p.open() as f:rows=list(csv.DictReader(f))
 report['csv_inventory'][p.name]={'rows':len(rows),'columns':list(rows[0]) if rows else [],'seeds':sorted(set(x['seed'] for x in rows if 'seed' in x)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
report['source_documents']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [r/'Blockchain Final Idea.pdf',r/'research_docs/evidence/source/ASFL-IoT-Paper.pdf']}
(r/'research_docs/evidence/provenance/integrity_check.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
