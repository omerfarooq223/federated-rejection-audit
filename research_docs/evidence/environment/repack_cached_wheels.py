"""Documented WP0 cache repack operation. Never overwrites a retained wheel.
Torch payload came from uv cache; pandas/pytz from bundled Python. Consult
wheel-integrity.json: bundled pandas binaries differed from original RECORD.
This script is provenance for the intermediate workaround, not a requirement to
prefer bundled pandas over a fresh registry wheel.
"""
import csv,pathlib,zipfile
workspace=pathlib.Path(__file__).resolve().parents[3]
cache=pathlib.Path('/Users/muhammadomerfarooq/.cache/uv/archive-v0/u2M62yUxVpRlQhra0NC65')
bundle=pathlib.Path('/Users/muhammadomerfarooq/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages')
items=[(cache,'torch-2.15.0','cp312-cp312-macosx_14_0_arm64'),(bundle,'pandas-2.2.3','cp312-cp312-macosx_11_0_arm64'),(bundle,'pytz-2026.6','py2.py3-none-any')]
for src,name,tag in items:
 out=workspace/'research_docs/evidence/environment/wheels'/f'{name}-{tag}.whl'
 if out.exists():print('Preserved existing',out);continue
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for row in csv.reader((src/f'{name}.dist-info/RECORD').read_text().splitlines()):
   p=src/row[0]
   if p.is_file() and not row[0].startswith('../') and '__pycache__' not in row[0]:z.write(p,row[0])
 print('Created',out)
