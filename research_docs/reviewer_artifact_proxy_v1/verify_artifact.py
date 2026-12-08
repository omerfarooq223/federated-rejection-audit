"""Verify the local reviewer artifact and restore deduplicated source snapshots."""
from pathlib import Path
import hashlib,json,os,shutil
ROOT=Path(__file__).resolve().parent

def digest(path):
    value=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(8388608),b''):
            value.update(block)
    return value.hexdigest()

manifest=json.loads((ROOT/'ARTIFACT_SHA256SUMS.json').read_text())
for relative,expected in manifest.items():
    path=ROOT/relative
    assert path.is_file() and digest(path)==expected,relative

restored=0
repository=ROOT/'ASFL-IoT-Research'
for batch in ['proxy_confirmation_brae_v1','proxy_confirmation_fltrust_v1']:
    path=repository/'experiments/results'/batch
    record=json.loads((path/'manifest.json').read_text())
    for relative,expected in record['source_hashes'].items():
        source=repository/relative
        assert digest(source)==expected,relative
        destination=path/'source_snapshot'/relative
        destination.parent.mkdir(parents=True,exist_ok=True)
        if not destination.exists():
            try:
                os.link(source,destination)
            except OSError:
                shutil.copyfile(source,destination)
            restored+=1
        assert digest(destination)==expected
print(json.dumps(dict(status='pass',hashed_files=len(manifest),snapshots_restored=restored)))
