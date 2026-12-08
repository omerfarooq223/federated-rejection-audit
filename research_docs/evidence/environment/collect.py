import datetime, importlib.metadata, json, os, pathlib, platform, shutil, subprocess, sys
import torch,numpy
root=pathlib.Path(__file__).resolve().parents[3]
commands=[['uname','-a'],['sw_vers'],['sysctl','-n','machdep.cpu.brand_string','hw.memsize','hw.ncpu'],['system_profiler','SPDisplaysDataType'],['uv','--version'],['tectonic','--version']]
raw=[]
for cmd in commands:
 p=subprocess.run(cmd,capture_output=True,text=True);raw.append(dict(command=cmd,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr))
manifest=dict(timestamp_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),user_timezone='Asia/Karachi',python=sys.version,executable=sys.executable,platform=platform.platform(),architecture=platform.machine(),cpu_count=os.cpu_count(),cuda_available=torch.cuda.is_available(),torch_cuda_version=torch.version.cuda,mps_available=torch.backends.mps.is_available(),mps_built=torch.backends.mps.is_built(),torch_threads=torch.get_num_threads(),torch_interop_threads=torch.get_num_interop_threads(),packages={d.metadata['Name']:d.version for d in importlib.metadata.distributions()},tool_paths={k:shutil.which(k) for k in ['pdflatex','latexmk','bibtex','tectonic','pdftoppm','nvidia-smi']},commands=raw,torch_config=torch.__config__.show())
out=root/'research_docs/evidence/environment';(out/('manifest-'+sys.argv[1]+'.json' if len(sys.argv)>1 else 'manifest.json')).write_text(json.dumps(manifest,indent=2));(out/'torch-config.txt').write_text(torch.__config__.show());print(json.dumps(manifest,indent=2))
