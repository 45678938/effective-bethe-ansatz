"""Run a finite parameter sweep and save every point plus a CSV and summary plot."""
import argparse
import csv
from dataclasses import asdict
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
import numpy as np
from eba.cli import save_run
from eba.solver import RunConfig, run


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,required=True)
    parser.add_argument('--parameter',choices=['strength','delta'],default='strength')
    parser.add_argument('--values',required=True,help='Comma-separated values, e.g. 0.0,0.1,0.3')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    try:
        config=json.loads(args.config.read_text(encoding='utf-8'))
        base=RunConfig(**config)
        base.validate()
        values=[float(v) for v in args.values.split(',')]
        if not values or not np.isfinite(values).all():
            raise ValueError('Sweep values must be finite.')
        if (base.model=='xxz') != (args.parameter=='delta'):
            raise ValueError('Sweep delta for xxz; strength for weak/strong.')
        if args.output.exists() and (not args.output.is_dir() or any(args.output.iterdir())):
            raise ValueError('Output must be a new or empty directory.')
    except (ValueError,TypeError,OSError) as exc:
        parser.error(str(exc))
    args.output.mkdir(parents=True,exist_ok=True)
    specification={'base_config':asdict(base),'parameter':args.parameter,'values':values,
                   'seed_rule':'base seed + point index; independent starts, no continuation'}
    (args.output/'sweep.json').write_text(json.dumps(specification,indent=2)+'\n',encoding='utf-8')
    rows=[]
    columns=['value','energy','target_energy','energy_error','eigenspace_fidelity','energy_variance','optimizer_success','elapsed_seconds','run_directory']
    for i,value in enumerate(values):
        point=asdict(base)
        point[args.parameter]=value
        point['seed']=base.seed+i
        summary,arrays,histories=run(RunConfig(**point))
        target=args.output/f'point_{i:03d}'
        save_run(target,summary,arrays,histories)
        row={key:summary[key] for key in columns if key in summary}
        row.update(value=value,run_directory=target.name)
        rows.append(row)
        # Preserve completed points even if a subsequent point fails.
        with (args.output/'sweep.csv').open('w',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        print(f"{i+1}/{len(values)} {args.parameter}={value:g}: E={summary['energy']:.8f}, F={summary['eigenspace_fidelity']:.8f}, converged={summary['optimizer_success']}",flush=True)
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(9,3.5),layout='constrained')
    axes[0].plot(values,[r['eigenspace_fidelity'] for r in rows],'o-',color='#186b8c')
    axes[0].set(ylabel='ED eigenspace fidelity',ylim=(-0.02,1.02))
    axes[1].plot(values,[r['energy_error'] for r in rows],'s-',color='#b85732')
    axes[1].set(ylabel='EBA energy - ED target energy')
    for ax in axes:
        ax.set_xlabel(args.parameter)
        ax.grid(alpha=0.2)
    fig.suptitle(f'{base.model} | L={base.length} | {base.ansatz} | sector level {base.level}')
    fig.savefig(args.output/'sweep.png',dpi=180)
    plt.close(fig)


if __name__=='__main__':
    main()

