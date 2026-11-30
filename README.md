# Effective Bethe Ansatz

**Research code, original numerical experiments, and reproducible small-system benchmarks.**

Companion project for **The Roaming Bethe Roots: An Effective Bethe Ansatz Beyond Integrability**, by Wenlong Zhao, Yunfeng Jiang, and Rui-Dong Zhu, *Chinese Physics Letters* **43**, 100001 (2026). [Paper](https://doi.org/10.1088/0256-307X/43/10/100001) · [Citation](CITATION.cff) · [中文说明](README.zh-CN.md)

The effective Bethe ansatz treats off-shell Bethe roots as variational parameters. This project studies the periodic Heisenberg chain with next-nearest-neighbor interactions, a staggered field, and XXZ anisotropy. The supplied experiments also explore generalized local-operator coefficients and site-dependent inhomogeneities.

![Author-supplied comparison of ansatz families](figures/previews/figure_06.png)

*Original supplied figure, preserved separately from the newly executed benchmarks below.*

## What is included

- **54 original Jupyter notebooks**, unchanged, with an indexed catalog and saved outputs.
- **21 original figure files** (9 PDF, 12 PNG), plus browsable PDF previews.
- **The supplied 9-page manuscript**, labeled with its original draft title.
- **A consolidated Python package** with seeded optimization, explicit symmetry sectors, and saved numerical outputs.
- **Executable examples, parameter sweeps, tests, and source checksums.**

The consolidated package is a small-system benchmark derived from the supplied code. It is not a claim that every published figure has been regenerated. Exact run-to-figure provenance, original random seeds, and complete sweep data were not supplied; details are in the [reproduction guide](docs/REPRODUCIBILITY.md).

## Quick start

Use Python 3.11 or newer. The included validation was performed on Windows with Python 3.13.9 and CPU PyTorch. Run these commands from the repository root:

```bash
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install and run:

```bash
python -m pip install -e ".[dev,notebooks]"
python scripts/run_demo.py --config configs/demo_weak_l4.json --output results/runs/my_first_run
```

If PowerShell activation is unavailable, use `.\.venv\Scripts\python.exe` instead of `python` in the commands above; activation is not required. Existing environments can use `python -m pip install -r requirements.txt` and the same `scripts/run_demo.py` entry point.

The L=4 weak-breaking example yields an energy near **−7.6** and eigenspace fidelity near **1**. Outputs:

| File | Contents |
|---|---|
| `summary.json` | Configuration, package versions, energy, ED reference, fidelity, entropy, convergence, runtime |
| `state.npz` | Complex state, real parameter vector, sector indices, eigenvalues, target eigenspace |
| `optimization.csv` | Objective values for every evaluation and random start |
| `diagnostics.png` | Optimization and entanglement plots |

Use a new output directory for each run; existing results are not overwritten.

## Examples

```bash
# Generalized coefficients, staggered field
python scripts/run_demo.py --config configs/demo_strong_extended_l4.json --output results/runs/strong_extended

# Generalized coefficients plus site inhomogeneities
python scripts/run_demo.py --config configs/demo_weak_inhomogeneous_l4.json --output results/runs/weak_inhomogeneous

# XXZ Hamiltonian with the original XXX trial-state family
python scripts/run_demo.py --config configs/demo_xxz_l4.json --output results/runs/xxz

# Lowest state in the M=1 sector; this is not a general full-spectrum excited-state selector
python scripts/run_demo.py --config configs/demo_weak_m1_l4.json --output results/runs/m1

# L=6 parameter scan; saves per-point states, sweep.csv, and sweep.png
python scripts/run_sweep.py --config configs/sweep_weak_l6.json --values "0.0,0.1,0.3" --output results/runs/weak_sweep
```

For an interactive introduction:

```bash
python -m jupyterlab notebooks/01_quickstart.ipynb
```

After editable installation, `python -m eba` or the `eba` command can replace `python scripts/run_demo.py`.

## Models and state families

Hamiltonians use **Pauli matrices**, periodic boundaries, and no factor of 1/4. With one-based site index n:

| Model | Hamiltonian |
|---|---|
| `weak` | Σ σₙ·σₙ₊₁ + λ Σ σₙ·σₙ₊₂ |
| `strong` | Σ σₙ·σₙ₊₁ − h Σ (−1)ⁿ σₙᶻ |
| `xxz` | Σ (σₙˣσₙ₊₁ˣ + σₙʸσₙ₊₁ʸ + Δσₙᶻσₙ₊₁ᶻ) |

The strong-field sign follows the original notebooks; the supplied manuscript uses the opposite sign. See [numerical conventions](docs/NUMERICAL_NOTES.md) for the relation.

| `--ansatz` | Tunable quantities | ED comparison sector |
|---|---|---|
| `xxx` | M complex roots | Exactly M down spins |
| `extended` | Roots and shared complex α, β, γ | Down-spin parity M mod 2 |
| `inhomogeneous` | Roots, α, β, γ, and L complex θ values | Down-spin parity M mod 2 |

`--level` is a zero-based **eigenvalue index within the selected sector**, counting degeneracies. For levels above the lowest distinct energy, the benchmark uses exact ED lower eigenspaces for deflation. It is explicitly an ED-assisted benchmark, not an independent scalable excited-state algorithm. Fidelity is computed against the entire degenerate target eigenspace.

The consolidated implementation supports **even L=4–10 on CPU** and uses dense sector diagonalization. It does not implement the manuscript's large-L sparse workflow or Bethe-equation initialization. The original notebook variants are retained for further development.

## Verified numerical snapshot

These runs were executed during project assembly with fixed seeds. Every listed optimizer reported success. Variational approximation error can remain after optimizer convergence.

| Run | EBA energy | ED target | Eigenspace fidelity |
|---|---:|---:|---:|
| Weak, L=4, λ=0.1, XXX ansatz | −7.60000000 | −7.60000000 | 1.00000000 |
| Weak, L=6, λ=0.1, XXX ansatz | −10.71189838 | −10.72011905 | 0.99938577 |
| Strong, L=6, h=0.1, XXX ansatz | −11.22264693 | −11.27530808 | 0.98339209 |
| Strong, L=4, h=0.3, extended | −8.08193800 | −8.22912387 | 0.97279760 |
| XXZ, L=4, Δ=1.3, XXX ansatz | −8.80085326 | −8.82575297 | 0.99797342 |

Exact values and environments are in [results/reference](results/reference). The L=6 EBA energies at coupling 0.1 agree to four decimal places with Tables I and II of the supplied manuscript. This check does not establish reproduction of all figures or optimizer trajectories.

## Repository guide

```text
src/eba/               Consolidated, tested numerical implementation
configs/               Small-system JSON configurations
scripts/               Demo, sweep, and archive verification entry points
notebooks/             Executable quick start and 54 original notebooks
figures/original/      Unchanged supplied PDFs and PNGs
figures/previews/      PDF previews for the gallery
paper/                 Supplied manuscript and BibTeX
results/reference/     Newly executed examples and sweep outputs
docs/                  Catalogs, scientific notes, reproduction and upload guides
provenance/            Original-file checksums and relative source paths
tests/                 Numerical and source-integrity checks
```

- [Notebook catalog](docs/NOTEBOOK_CATALOG.md): original names, stable IDs, and main-block settings.
- [Figure gallery](docs/FIGURE_GALLERY.md): all supplied results.
- [Reproduction guide](docs/REPRODUCIBILITY.md): what can be rerun and what remains unverified.
- [Numerical notes](docs/NUMERICAL_NOTES.md): conventions and legacy caveats.
- [Validation record](docs/VALIDATION.md): executed checks and benchmark values.
- [GitHub upload guide / 上传指南](docs/GITHUB_UPLOAD.zh-CN.md).

## Tests and citation

```bash
python -m pytest -q
python scripts/verify_archive.py
```

Tests compare the new implementation with definitions extracted from the original notebooks, check gradients by finite differences, verify symmetry support and known energies, and validate all original-file checksums. The included GitHub Actions workflow is configured for future pushes; no hosted CI run has occurred yet.

Please cite the paper using [CITATION.cff](CITATION.cff) or [BibTeX](paper/references.bib). No software license has been selected; see [license status](LICENSE_STATUS.md).

