"""Build a private-upload research bundle; never uploads or pushes."""
from pathlib import Path
import ast
import hashlib
import json
import zipfile

ROOT=Path(__file__).resolve().parents[2];out=ROOT/'experiments/kaggle/asfl_exclusion_research.zip'
if out.exists():raise FileExistsError(out)
files=[ROOT/'pyproject.toml',ROOT/'requirements.txt',ROOT/'LICENSE',ROOT/'README.md']
files+=list((ROOT/'asfl_iot').glob('*.py'))+list((ROOT/'tests').glob('*.py'))
files+=list((ROOT/'experiments/pilot').glob('*.py'))+list((ROOT/'experiments/configs').glob('pilot_v*.json'))
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(set(files)):z.write(p,p.relative_to(ROOT))
    z.writestr('bundle_manifest.json',json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(files))},indent=2))
code=[
'''from pathlib import Path
import os, sys, json, subprocess, zipfile, datetime, shutil, hashlib
inputs=Path('/kaggle/input')
archives=list(inputs.rglob('asfl_exclusion_research.zip'))
# Kaggle may automatically extract uploaded ZIP archives.
roots=[]
for candidate in inputs.rglob('bundle_manifest.json'):
    try:
        info=json.loads(candidate.read_text())
        if 'asfl_iot/federated.py' in info and 'experiments/pilot/run_pilot.py' in info:
            roots.append(candidate.parent)
    except (ValueError,OSError):
        pass
work=Path('/kaggle/working/asfl_research')
work.mkdir(exist_ok=False)
if len(archives)==1:
    with zipfile.ZipFile(archives[0]) as bundle: bundle.extractall(work)
elif not archives and len(roots)==1:
    source=roots[0]
    payload=json.loads((source/'bundle_manifest.json').read_text())
    for name in [*payload,'bundle_manifest.json']:
        destination=work/name
        destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source/name,destination)
else:
    raise RuntimeError('Attach exactly one private ASFL research dataset containing the ZIP or its extracted bundle_manifest.json.')
payload=json.loads((work/'bundle_manifest.json').read_text())
assert all(hashlib.sha256((work/name).read_bytes()).hexdigest()==expected for name,expected in payload.items()), 'Bundle payload hashes do not match.'
print('Verified source bundle:',len(payload),'files')
os.chdir(work)
subprocess.run([sys.executable,'-m','pip','install','-q','-e','.','pytest'],check=True)
''',
'''import torch, platform
print('Python:',sys.version,'Platform:',platform.platform())
print('PyTorch:',torch.__version__,'CUDA:',torch.cuda.is_available())
if torch.cuda.is_available(): print('GPU:',torch.cuda.get_device_name(0))
with open('/kaggle/working/research_validation.log','w') as log:
    result=subprocess.run([sys.executable,'-m','pytest','-q','tests','experiments/pilot/test_research.py'],stdout=log,stderr=subprocess.STDOUT)
print(Path('/kaggle/working/research_validation.log').read_text())
assert result.returncode==0, 'Validation failed: preserve the log and investigate before running the grid.'
''',
'''# These seeds were held out from the initial five-seed pilot and are now run locally.
# Keep them fixed only for cross-environment replay; they are not new seeds now.
settings=json.loads((work/'experiments/configs/pilot_v2.json').read_text())
settings['seeds']=[2,3,5,11,13,17,19,23,29,31]
settings['status']='Optional cross-environment replay of the locally evaluated held-out-seed set'
config=Path('/kaggle/working/heldout_config.json')
config.write_text(json.dumps(settings,indent=2))
# CPU is adequate for the present SmallMLP pilot. CUDA is optional, not required.
device='cpu'
run=Path('/kaggle/working')/('heldout_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
command=[sys.executable,'-u','experiments/pilot/run_pilot.py','--config',str(config),'--out',str(run),'--device',device]
with open(str(run)+'.log','w') as log:
    result=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
print(Path(str(run)+'.log').read_text()[-6000:])
assert result.returncode==0, 'Run failed; keep every partial output and the log.'
''',
'''archive=Path('/kaggle/working/asfl_heldout_results.zip')
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as bundle:
    for item in sorted(run.rglob('*')):
        if item.is_file(): bundle.write(item,Path('run')/item.relative_to(run))
    bundle.write(Path(str(run)+'.log'),'execution.log')
    bundle.write(Path('/kaggle/working/research_validation.log'),'research_validation.log')
    bundle.write(config,'heldout_config.json')
print('Download this one file and return it for analysis:',archive)
'''
]
for cell in code:ast.parse(cell)
notebook={'nbformat':4,'nbformat_minor':5,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}},'cells':[
 {'cell_type':'markdown','metadata':{},'source':['# ASFL-IoT exclusion research: independent replication\n','Attach the ZIP as a **private** Kaggle dataset. Enable Internet for dependency installation. This notebook does not upload or publish anything. The local pilot did not establish sustained rejection amplification. Preserve negative results. CPU is sufficient for this pilot; no GPU timing or cross-platform equality claim is made.\n','The original authors and source license are retained. A full IoT benchmark and mitigation study have not been implemented.\n']},
 *[{'cell_type':'code','metadata':{},'execution_count':None,'outputs':[],'source':c.splitlines(keepends=True)} for c in code]]}
for i,cell in enumerate(notebook['cells']):cell['id']=f'asfl-replication-{i}'
(ROOT/'experiments/kaggle/replicate_pilot.ipynb').write_text(json.dumps(notebook,indent=2))
print(out,'bytes',out.stat().st_size,'SHA256',hashlib.sha256(out.read_bytes()).hexdigest())
