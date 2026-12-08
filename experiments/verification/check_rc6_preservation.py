"""Read-only baseline and RC1--5/scientific-payload preservation checks."""
import hashlib,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];WS=ROOT.parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();accepted='98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563';assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==accepted
tracked=subprocess.check_output(['git','ls-files'],cwd=ROOT,text=True).splitlines();changes=[]
for name in tracked:
 original=subprocess.check_output(['git','show',accepted+':'+name],cwd=ROOT)
 if hashlib.sha256(original).hexdigest()!=sha(ROOT/name):changes.append(name)
assert changes==['.gitignore'],changes
archives={}
for rev in range(1,6):
 folder=WS/f'research_docs/submission_review_rc{rev}';m=json.loads((folder/'package_manifest.json').read_text())
 for name,v in m.items():
  p=folder/name;assert sha(p)==v['sha256'];archives[str(p.relative_to(WS))]=v['sha256']
old=WS/'research_docs/submission_review_rc5/research_artifact_rc5.zip'
with zipfile.ZipFile(old) as z:manifest=json.loads(z.read('SHA256SUMS.json'))
count=0
for name,digest in manifest.items():
 if any(name.startswith('ASFL-IoT-Research/'+prefix) for prefix in ['analysis/','experiments/results/','experiments/configs/','data/','asfl_iot/','tests/']):
  assert sha(WS/name)==digest,name;count+=1
result=dict(status='pass',accepted_sha=accepted,tracked_files=len(tracked),accepted_tracked_changes=changes,qualification='Only historical .gitignore differs; no accepted implementation/test/result change',prior_archives=archives,prior_rc5_scientific_payloads_unchanged=count)
p=WS/'research_docs/evidence/diagnostic_transfer_v1/preservation_checks.json';assert not p.exists();p.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
