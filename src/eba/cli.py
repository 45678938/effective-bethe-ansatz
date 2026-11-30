import argparse
import csv
from dataclasses import fields
import json
from pathlib import Path
import sys

import numpy as np

from .solver import RunConfig, run


def save_run(output, summary, arrays, histories):
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"Output directory is not empty: {output}. Choose a new directory.")
    output.mkdir(parents=True, exist_ok=True)
    (output/'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    np.savez_compressed(output/'state.npz', **arrays)
    with (output/'optimization.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['attempt', 'evaluation', 'objective'])
        for a, history in enumerate(histories):
            writer.writerows((a, i, v) for i, v in enumerate(history))
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), layout='constrained')
    for a, history in enumerate(histories):
        axes[0].plot(history, label=f'Start {a+1}', lw=1.3)
    axes[0].axhline(summary['target_energy'], color='black', ls='--', lw=1, label='ED target')
    axes[0].set(xlabel='Objective evaluation', ylabel='Penalized energy', title='Optimization')
    axes[0].legend(fontsize=8)
    cuts = np.arange(1, summary['config']['length'])
    axes[1].plot(cuts, summary['entropy_nats'], 'o-', label='EBA')
    if summary['target_degeneracy'] == 1:
        axes[1].plot(cuts, summary['ed_reference_entropy_nats'], 'x--', label='ED')
    axes[1].set(xlabel='Subsystem length', ylabel='Entropy (nats)', title='Bipartite entanglement')
    axes[1].legend()
    fig.suptitle(f"{summary['config']['model']} | L={summary['config']['length']} | {summary['config']['ansatz']} | F={summary['eigenspace_fidelity']:.6f}")
    fig.savefig(output/'diagnostics.png', dpi=160)
    plt.close(fig)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Reproducible small-system Effective Bethe Ansatz benchmark')
    parser.add_argument('--config', type=Path, help='JSON config; CLI arguments override its values')
    parser.add_argument('--model', choices=['weak', 'strong', 'xxz'])
    parser.add_argument('--ansatz', choices=['xxx', 'extended', 'inhomogeneous'])
    for name in ('length', 'magnons', 'level', 'attempts', 'maxiter', 'seed'):
        parser.add_argument('--'+name, type=int)
    for name in ('strength', 'delta', 'ftol', 'gtol'):
        parser.add_argument('--'+name, type=float)
    parser.add_argument('--output', type=Path, required=True, help='A new or empty directory for this run')
    args = parser.parse_args(argv)
    try:
        values = json.loads(args.config.read_text(encoding='utf-8')) if args.config else {}
        allowed = {f.name for f in fields(RunConfig)}
        if not isinstance(values, dict) or set(values)-allowed:
            raise ValueError('Config must be an object containing only RunConfig fields.')
        values.update({k:v for k,v in vars(args).items() if k in allowed and v is not None})
        if values.get('model') == 'xxz' and 'strength' not in values:
            values['strength'] = 0.0
        if args.output.exists() and (not args.output.is_dir() or any(args.output.iterdir())):
            raise ValueError('Output must be a new or empty directory.')
        summary, arrays, histories = run(RunConfig(**values))
        save_run(args.output, summary, arrays, histories)
    except (ValueError, OSError, RuntimeError, TypeError) as exc:
        parser.error(str(exc))
    print(f"EBA energy: {summary['energy']:.10f}")
    print(f"ED sector target: {summary['target_energy']:.10f}")
    print(f"Eigenspace fidelity: {summary['eigenspace_fidelity']:.10f}")
    print(f"Optimizer success: {summary['optimizer_success']}")
    print(f"Results: {args.output}")
    if not summary['optimizer_success']:
        print('Best attempt did not meet optimizer stopping criteria; inspect summary.json.', file=sys.stderr)

