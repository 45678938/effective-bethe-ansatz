# Reproduction guide

## Three evidence levels

1. **Preserved source assets:** 54 notebooks, 21 figures, and the supplied manuscript, verified against SHA-256 hashes in `provenance/source_manifest.json`.
2. **Verified implementation equivalence:** the modular Hamiltonians and normalized trial states match representative original definitions; finite-difference checks validate the gradient; known ED energies and symmetry support are tested.
3. **New seeded benchmark runs:** 5 L=4 examples and weak/strong L=6 scans at 0, 0.1, 0.3, saved under `results/reference/`. These do not constitute regeneration of every paper figure.

## Rerun included reference results

From the repository root, install the dependencies described in the main README. Change only the output directory to rerun each included JSON configuration:

```bash
python scripts/run_demo.py --config configs/demo_weak_l4.json --output results/runs/recheck_weak_l4
python scripts/run_demo.py --config configs/demo_strong_extended_l4.json --output results/runs/recheck_strong
python scripts/run_demo.py --config configs/demo_weak_inhomogeneous_l4.json --output results/runs/recheck_inhomogeneous
python scripts/run_demo.py --config configs/demo_xxz_l4.json --output results/runs/recheck_xxz
python scripts/run_demo.py --config configs/demo_weak_m1_l4.json --output results/runs/recheck_m1
python scripts/run_sweep.py --config configs/sweep_weak_l6.json --values "0.0,0.1,0.3" --output results/runs/recheck_weak_scan
python scripts/run_sweep.py --config configs/sweep_strong_l6.json --values "0.0,0.1,0.3" --output results/runs/recheck_strong_scan
```

The initial parameters are reproducible for a fixed seed; floating-point behavior, convergence paths, and timings may differ across hardware and dependency versions. `requirements-tested.txt` records the tested top-level versions, not a complete lockfile. `optimizer_success` describes the stopping criterion; use energy error, variance, and fidelity to assess approximation quality.

## Manuscript and figure associations

Figure and table numbering refers to the supplied **An Effective Bethe Ansatz for Non-integrable Models** PDF. Topic associations are based on visible content and code families. They are not verified one-to-one generation mappings.

| Topic in supplied manuscript | Relevant original notebook groups | Supplied figure examples | Status |
|---|---|---|---|
| Table I, weak-breaking energies | `weak_breaking` | — | New L=4 and L=6 checks at λ=0.1; full table not rerun |
| Table II, strong-breaking energies | `strong_breaking` | — | New L=6 EBA check at h=0.1; full table not rerun |
| Fig. 1, baseline fidelity and entropy | `weak_breaking`, `strong_breaking` | `fidelity_weak_ground.pdf`, `fidelity_strong_ground.pdf`, two `entanglement_entropy_*_L8.pdf` files | Figures preserved; complete historical scans unverified |
| Fig. 2, Bethe-root distributions | baseline weak/strong groups | six `figures/original/l8/` PNGs | Topic match; exact run association unknown |
| Fig. 3, XXX ansatz for XXZ | `xxz` | `fidelity_three_deformations.png` includes an integrable comparison | No separate exact source file identified for every panel |
| Fig. 4, generalized coefficients | `weak_breaking_extended`, `strong_breaking_extended` | `fidelity weak-8.pdf`, `fidelity strong-8-log.pdf`, extended-fidelity PNGs | Historical curves preserved; new L=4 generalized example executed |
| Inhomogeneous extension | `weak_breaking_inhomogeneous`, `strong_breaking_inhomogeneous` | `fidelity_comparison_L8_inhomogeneous.png`, `fidelity_comparison_8v_inh.pdf` | New L=4 example executed; original full scan unverified |
| Size scaling, including L up to 20 | several families | `eba_vs_L_all_models.pdf` | Supplied plot only; new dense package is limited to L≤10 |

## Historical notebooks

Open notebooks from the [catalog](NOTEBOOK_CATALOG.md) and inspect their final main block before execution. Some default to 30 starts, thousands of iterations, and expensive diagonalization. In Jupyter, `__name__` is `__main__`, so running a cell can start its full calculation. Begin with small L and reduced attempts; use `device="cpu"` with this validated environment. Running all 54 notebooks is neither necessary nor claimed as completed.

Original files retain their saved outputs. The original dataset contains no separate complete per-figure CSV/NPZ sweep archive or verified figure-generation manifest. Some notebook cells include plotting or printed data, but they do not establish the source of every supplied plot. This project does not digitize curves and present them as original numerical data.

## Remaining steps for exact paper-figure reproduction

- Establish the exact notebook revision and parameters for each panel.
- Recover or regenerate the per-point states, roots, and raw observables.
- Record original or replacement seeds, bounds, target sectors, and fidelity conventions.
- Resolve any mismatched labels or fidelity definitions noted in [numerical notes](NUMERICAL_NOTES.md).
- Validate high-L sparse algorithms independently before claiming L=20 reruns.

The supplied artifacts and their limitations are preserved so that these additions can be made without losing the research history.

