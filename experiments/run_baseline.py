"""Run an unchanged ASFL-IoT baseline into a new output directory."""
import argparse
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from asfl_iot import DEFAULT_CONFIG, run_federated
import pandas as pd
import torch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=ROOT / 'experiments/configs/baseline_cpu.json')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / 'configuration.json').write_text(json.dumps({'arguments': config, 'defaults': DEFAULT_CONFIG}, indent=2) + '\n')
    manifest = {
        'command': [sys.executable, *sys.argv],
        'cwd': str(Path.cwd()),
        'baseline_sha': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'branch': subprocess.check_output(['git', 'branch', '--show-current'], cwd=ROOT, text=True).strip(),
        'python': sys.version, 'platform': platform.platform(),
        'packages': {name: importlib.metadata.version(name) for name in ['torch', 'numpy', 'pandas', 'scipy', 'scikit-learn', 'pytest']},
        'torch_threads': torch.get_num_threads(), 'cuda_available': torch.cuda.is_available(),
        'device': config['device'], 'exit_code': None,
    }
    started = time.perf_counter()
    try:
        history = run_federated(**config)
        history.to_csv(args.out / 'round_history.csv', index=False)
        final = history.iloc[-1].to_dict()
        archive = pd.read_csv(ROOT / 'results/byzantine_results.csv')
        match = archive[(archive.seed == config['seed']) & (archive.method == config['method']) & (archive.byz_frac == config['byz_frac'])]
        comparison = {'final': final, 'archived_matching_rows': match.to_dict('records')}
        if len(match) == 1:
            comparison['differences'] = {key: float(final[key] - match.iloc[0][key]) for key in ['accuracy', 'macro_f1', 'used_clients', 'detected']}
        (args.out / 'comparison.json').write_text(json.dumps(comparison, indent=2) + '\n')
        print(json.dumps(comparison, indent=2))
        manifest['exit_code'] = 0
    except BaseException:
        manifest['exit_code'] = 1
        raise
    finally:
        manifest['elapsed_seconds'] = time.perf_counter() - started
        (args.out / 'run_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
