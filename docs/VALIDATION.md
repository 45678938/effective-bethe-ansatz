# Validation record

Validated on 2026-11-30, Windows, Python 3.13.9, CPU.

- 24 numerical/source-integrity tests passed (pytest).
- 55 notebooks passed schema and code-syntax validation (54 originals plus quick start).
- 76 original assets matched their SHA-256 checksums.
- 11 saved benchmark points were checked by recomputing energy, state norm, and fidelity from the saved NPZ state.
- Editable package installation and `python -m eba --help` passed in a workspace virtual environment using existing scientific dependencies.
- All local Markdown links resolved.
- Quick-start code cells were run sequentially using Python with captured stdout and Matplotlib plots. An external Jupyter-kernel launch stalled in this environment, so the Jupyter front end itself was not validated.
- Hosted GitHub Actions has not run; this folder has not been published to GitHub.
- All historical optimization blocks and all paper figures have not been rerun. See the reproduction guide.

## Saved benchmark points

| Output | EBA energy | ED target | Fidelity | Optimizer success |
|---|---:|---:|---:|---|
| [results/reference/demo_strong_extended_l4/summary.json](../results/reference/demo_strong_extended_l4/summary.json) | -8.0819380018 | -8.2291238730 | 0.9727976037 | True |
| [results/reference/demo_weak_inhomogeneous_l4/summary.json](../results/reference/demo_weak_inhomogeneous_l4/summary.json) | -6.8000000000 | -6.8000000000 | 1.0000000000 | True |
| [results/reference/demo_weak_l4/summary.json](../results/reference/demo_weak_l4/summary.json) | -7.6000000000 | -7.6000000000 | 1.0000000000 | True |
| [results/reference/demo_weak_m1_l4/summary.json](../results/reference/demo_weak_m1_l4/summary.json) | -3.6000000000 | -3.6000000000 | 1.0000000000 | True |
| [results/reference/demo_xxz_l4/summary.json](../results/reference/demo_xxz_l4/summary.json) | -8.8008532622 | -8.8257529665 | 0.9979734220 | True |
| [results/reference/sweep_weak_l6/point_000/summary.json](../results/reference/sweep_weak_l6/point_000/summary.json) | -11.2111025509 | -11.2111025509 | 1.0000000000 | True |
| [results/reference/sweep_weak_l6/point_001/summary.json](../results/reference/sweep_weak_l6/point_001/summary.json) | -10.7118983844 | -10.7201190466 | 0.9993857737 | True |
| [results/reference/sweep_weak_l6/point_002/summary.json](../results/reference/sweep_weak_l6/point_002/summary.json) | -9.7137181545 | -9.8000000000 | 0.9925182714 | True |
| [results/reference/sweep_strong_l6/point_000/summary.json](../results/reference/sweep_strong_l6/point_000/summary.json) | -11.2111025509 | -11.2111025509 | 1.0000000000 | True |
| [results/reference/sweep_strong_l6/point_001/summary.json](../results/reference/sweep_strong_l6/point_001/summary.json) | -11.2226469263 | -11.2753080773 | 0.9833920926 | True |
| [results/reference/sweep_strong_l6/point_002/summary.json](../results/reference/sweep_strong_l6/point_002/summary.json) | -11.3109564282 | -11.7249381072 | 0.8961132113 | True |

Raw validation metadata: [validation.json](../provenance/validation.json).
