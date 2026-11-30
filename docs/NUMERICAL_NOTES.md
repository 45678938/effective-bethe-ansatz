# Numerical conventions and legacy audit

## Reference implementation and changes

The modular code follows the local Hamiltonian and B-action definitions in:

- `nb18`: `weakly broken/ground_state.ipynb` — weak-breaking Hamiltonian and original XXX trial states.
- `nb12`: `strongly broken/基态.ipynb` — staggered-field Hamiltonian.
- `nb42`: `xxz/基态.ipynb` — XXZ Hamiltonian.
- `nb04`: `strongly broken paramaters/基态.ipynb` — complex shared α, β, γ coefficients.
- `nb51`: `θparamater/(𝑢+𝜃_𝑖 )ground stateλ=0.1，0.2，0.3，0.4.ipynb` — additional complex site θ values.

The [catalog](NOTEBOOK_CATALOG.md) links these stable IDs to the archived paths. Unit tests extract only definitions and Pauli dictionaries; they do not execute the original full optimization blocks.

The new package changes engineering and benchmark choices: seed-controlled local random generators; bounded small initial values; normalization after each B action; propagation of only the monodromy column needed for B; one joint objective/gradient evaluation per SciPy request; CPU complex128 arithmetic; explicit sector ED; eigenspace rather than arbitrary single-eigenvector fidelity; saving optimizer statuses and arrays. Original notebooks are unchanged. New random trajectories and local minima need not match historical outputs.

## Hamiltonian sign and normalization

All model operators use Pauli matrices, not spin matrices S=σ/2. Energies therefore must not be compared to spin-normalized conventions without rescaling. The L=4 weak model retains both directed next-nearest-neighbor terms in the original periodic sum; there is no extra division by two.

In the strong-breaking notebooks, `xxx_hamiltonian_sparse` first returns `-H_XXX`, and `build_full_hamiltonian_sparse` returns the negative of `H0+h*Hz`. The net Hamiltonian is **H_XXX − h Σ cos(πn)σ_n^z**, with n=1,...,L. This is preserved. Equation (8) of the supplied manuscript uses the opposite field sign. Global spin inversion maps h to −h for these models, so spectra agree, while states and local magnetizations require the corresponding transformation. Do not silently compare eigenvectors from opposite conventions.

## Local operator and parameter conventions

With physical Pauli X,Y,Z, the generalized local operator is

```text
L11 = (u + theta_n) I + i gamma Z/2
L22 = (u + theta_n) I - i gamma Z/2
L12 = i (alpha X - i beta Y)/2
L21 = i (alpha X + i beta Y)/2
```

For `xxx`, α=β=γ=1 and θ=0. The generalized coefficients are shared across all roots/sites. The real parameter array stores Re/Im pairs in this order: M roots, then L theta values if present, then α/β/γ if present. Bounds are [-3,3] for root components and [-5,5] for other components.

The code uses **u+θ**, whereas the manuscript's monodromy formula uses u−θ; compare using θ_paper=−θ_code. With free u and θ there is a shift redundancy; this package does not gauge-fix it. The manuscript's β,γ symbols are not a one-to-one naming map to the three freely complex coefficients in the notebooks. The label `extended` avoids asserting Yang--Baxter integrability for every unconstrained optimized coefficient combination. No Yang--Baxter verification is included.

## Target state, degeneracy, and fidelity

An XXX B operator increases the down-spin count by one; M applications therefore remain in a fixed-M sector. The generalized off-diagonal blocks can flip either direction, preserving only down-spin parity after M applications. All included Hamiltonians conserve down-spin count and hence parity.

ED is performed in the sector accessible to the ansatz. `level=0` means the lowest ED eigenvalue in this sector, not necessarily the global ground state. `level=1` means the next eigenvalue counting degeneracy, not necessarily a new distinct energy. For a target above the sector minimum, all ED states strictly below its energy enter the deflation penalty. The penalty exceeds the sector bandwidth. This exact-state assistance is disclosed, and the program does not claim scalable independent excited-state preparation.

Fidelity is Σ_j |<v_j|ψ>|² over an orthonormal basis of the complete target eigenspace, using an absolute 1e-8 energy tolerance. This is invariant to eigenbasis rotations at degeneracy. Entropy uses natural logarithms (nats); the ED entropy is that of one basis vector and is not unique at degeneracy. The diagnostic plot omits the ED entropy curve when the target is degenerate.

## Observed caveats in the original notebooks

- `nb04` is named “ground state” and minimizes energy, but its saved source calculates reported fidelity as the sum of overlaps with ED states 1 and 2 (first and second excited eigenvectors), not ED state 0. It is preserved and is not used to define new ground-state fidelity.
- `nb17` uses exact ED ground-state deflation, scans several penalty weights, and accepts candidates using an ED fidelity threshold. Its output is an ED-assisted experiment.
- Some starts are drawn from very broad displaced normal distributions and then passed to tightly bounded L-BFGS-B, which clips initial points to the bounds. The consolidated initialization is intentionally different.
- Many notebooks automatically choose CUDA, while creating optimizer parameter tensors on CPU. CPU is the tested route for this release; historical GPU branches have not been certified.
- No explicit random seeds were found in the supplied notebook code. Saved execution outputs may belong to earlier manual parameter edits; they are historical records, not provenance-complete reruns.
- `Untitled`, `Copy1`, and similarly named variants are retained individually. No two complete extracted code bodies were exactly identical in this supplied set.

These are code-level observations, not an assessment of the validity of the published results.

