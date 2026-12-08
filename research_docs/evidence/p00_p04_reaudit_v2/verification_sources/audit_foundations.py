"""P00/P01 recovery, provenance and machine audit. Existing evidence is read-only."""
import argparse
import hashlib
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import time

ROOT=Path(__file__).resolve().parents[2];WORK=ROOT.parent
BASE='98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args=p.parse_args();out=args.out.resolve();out.mkdir(parents=True,exist_ok=False)
    calls=[];start=time.time()
    snapshot=out/'verification_sources';snapshot.mkdir()
    for f in (ROOT/'experiments/verification').glob('*.py'):shutil.copy2(f,snapshot/f.name)
    (out/'verification_source_hashes.json').write_text(json.dumps({f.name:sha(f) for f in snapshot.glob('*.py')},indent=2))
    def run(label,cmd,cwd=ROOT):
        result=subprocess.run(cmd,cwd=cwd,text=True,capture_output=True)
        (out/f'{label}.stdout.log').write_text(result.stdout);(out/f'{label}.stderr.log').write_text(result.stderr)
        calls.append(dict(label=label,command=list(map(str,cmd)),cwd=str(cwd),exit_code=result.returncode));(out/'commands.json').write_text(json.dumps(calls,indent=2))
        assert result.returncode==0,f'{label}: exit {result.returncode}; inspect retained logs'
        return result.stdout.strip()
    try:
        baseline=WORK/'research_docs/evidence/provenance';expected=json.loads((baseline/'snapshot-hashes.json').read_text())
        for filename,record in expected.items():assert sha(baseline/filename)==record['sha256']
        assert run('head',['git','rev-parse','HEAD'])==BASE
        assert run('branch',['git','branch','--show-current'])=='codex/model-mediated-exclusion'
        assert run('main',['git','rev-parse','main'])==BASE
        run('git_fsck',['git','fsck','--full']);run('bundle_verify',['git','bundle','verify',str(baseline/'accepted.bundle')])
        inventory=json.loads((baseline/'tracked-sha256.json').read_text());changed=[]
        for row in inventory:
            if sha(ROOT/row['path'])!=row['sha256']:changed.append(row['path'])
        assert changed==['.gitignore'],changed
        with tarfile.open(baseline/'accepted.tar.gz') as archive:
            for row in inventory:
                data=archive.extractfile(row['path']).read();assert hashlib.sha256(data).hexdigest()==row['sha256']
        restored=out/'recovered_source';run('recover_clone',['git','clone','--quiet','--no-hardlinks',str(baseline/'accepted.bundle'),str(restored)])
        assert run('recovered_head',['git','rev-parse','HEAD'],restored)==BASE
        for row in inventory:assert sha(restored/row['path'])==row['sha256']
        (out/'P00.json').write_text(json.dumps(dict(status='pass',baseline_sha=BASE,tracked_files=len(inventory),current_nonbaseline_paths=changed,bundle_and_tar_hashes_verified=True,tar_all_tracked_payloads_verified=True,bundle_recovery_all_tracked_payloads_verified=True,git_fsck_passed=True,original_results_unchanged=True),indent=2))
        import torch
        resources=dict(python=sys.version,executable=sys.executable,platform=platform.platform(),machine=platform.machine(),logical_cpus=os.cpu_count(),cpu=run('cpu',['sysctl','-n','machdep.cpu.brand_string']),physical_ram_bytes=int(run('ram',['sysctl','-n','hw.memsize'])),os_version=run('os',['sw_vers']),cuda_available=torch.cuda.is_available(),cuda_version=torch.version.cuda,mps_available=torch.backends.mps.is_available(),device_used='cpu',torch_threads=torch.get_num_threads(),torch_interop_threads=torch.get_num_interop_threads(),packages={p:importlib.metadata.version(p) for p in ['torch','numpy','pandas','scipy','scikit-learn','pytest']},environment_caveat='Preserved bundled pandas payload has 44 recorded binary RECORD mismatches; this does not constitute a clean independent environment. P11 remains open.')
        (out/'environment.json').write_text(json.dumps(resources,indent=2))
        dependency_command=[sys.executable,'-m','pip','check'] if importlib.util.find_spec('pip') else [shutil.which('uv'),'pip','check','--python',sys.executable]
        assert dependency_command[0] is not None
        run('dependency_check',dependency_command)
        run('recovered_baseline',['/usr/bin/time','-l',sys.executable,str(ROOT/'experiments/verification/replay_reference.py'),'--source-root',str(restored),'--config',str(ROOT/'experiments/configs/baseline_cpu.json'),'--reference',str(WORK/'research_docs/evidence/baseline/brae_seed42'),'--out',str(out/'recovered_baseline')])
        (out/'summary.json').write_text(json.dumps(dict(status='pass',P00='pass',P01='pass_with_environment_provenance_qualification',wall_seconds=time.time()-start,commands=len(calls)),indent=2));print('P00/P01 recovery and canonical replay passed')
    except BaseException:
        import traceback
        (out/'failure.txt').write_text(traceback.format_exc());raise

if __name__=='__main__':main()
