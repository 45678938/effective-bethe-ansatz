"""Seeded, CPU-only finite-size benchmark; dense ED is an explicit dependency."""
from dataclasses import asdict, dataclass
import platform
import time

import numpy as np
import scipy
from scipy.linalg import eigh
from scipy.optimize import minimize
import torch

from . import __version__
from .ansatz import BetheAnsatz, ANSATZE
from .models import hamiltonian, sector_indices, validate_length
from .observables import entanglement_entropy, fidelity_to_subspace


@dataclass
class RunConfig:
    model: str = "weak"
    length: int = 4
    strength: float = 0.1
    delta: float = 1.0
    ansatz: str = "xxx"
    magnons: int | None = None
    level: int = 0
    attempts: int = 3
    maxiter: int = 300
    seed: int = 42
    ftol: float = 1e-12
    gtol: float = 1e-8

    def validate(self):
        validate_length(self.length)
        if self.model not in {"weak", "strong", "xxz"} or self.ansatz not in ANSATZE:
            raise ValueError("Unknown model or ansatz.")
        for name in ("level", "attempts", "maxiter", "seed"):
            if type(getattr(self, name)) is not int:
                raise ValueError(f"{name} must be an integer.")
        if self.level < 0 or self.attempts < 1 or self.maxiter < 1 or self.seed < 0:
            raise ValueError("level/seed must be nonnegative; attempts/maxiter must be positive.")
        if not np.isfinite([self.strength, self.delta, self.ftol, self.gtol]).all() or self.ftol <= 0 or self.gtol <= 0:
            raise ValueError("Parameters must be finite; tolerances must be positive.")
        if self.magnons is None:
            self.magnons = self.length // 2
        if type(self.magnons) is not int or not 1 <= self.magnons <= self.length:
            raise ValueError("magnons must be between 1 and length.")


def run(config: RunConfig):
    config.validate()
    started = time.perf_counter()
    H = hamiltonian(config.length, config.model, config.strength, config.delta)
    indices = sector_indices(config.length, config.magnons, config.ansatz)
    hs = H[indices][:, indices].toarray()
    eigenvalues, eigenvectors = eigh(hs)
    if config.level >= len(eigenvalues):
        raise ValueError("level is outside the chosen symmetry sector.")
    target_energy = eigenvalues[config.level]
    tolerance = 1e-8
    target_mask = np.abs(eigenvalues-target_energy) <= tolerance
    lower_mask = eigenvalues < target_energy-tolerance
    target_basis = eigenvectors[:, target_mask]
    lower_basis = eigenvectors[:, lower_mask]
    # A shift exceeding the sector bandwidth lifts every lower ED eigenvector.
    penalty = float(eigenvalues[-1]-eigenvalues[0]+1)
    h_tensor = torch.tensor(hs, dtype=torch.complex128)
    lower_tensor = torch.tensor(lower_basis, dtype=torch.complex128)
    index_tensor = torch.tensor(indices, dtype=torch.long)
    ansatz = BetheAnsatz(config.length, config.magnons, config.ansatz)
    rng = np.random.default_rng(config.seed)
    best = None
    attempts = []
    histories = []

    for attempt in range(config.attempts):
        history = []
        def objective(values):
            params = torch.tensor(values, dtype=torch.float64, requires_grad=True)
            psi = ansatz.state(params)[index_tensor]
            energy = torch.vdot(psi, h_tensor @ psi).real
            overlap = torch.sum(torch.abs(lower_tensor.conj().T @ psi)**2)
            loss = energy + penalty*overlap
            loss.backward()
            value = float(loss.detach())
            gradient = params.grad.detach().numpy().copy()
            if not np.isfinite(value) or not np.isfinite(gradient).all():
                raise FloatingPointError("Non-finite objective/gradient.")
            history.append(value)
            return value, gradient

        try:
            fit = minimize(objective, ansatz.initial_parameters(rng), method="L-BFGS-B", jac=True,
                           bounds=ansatz.bounds, options={"maxiter": config.maxiter, "ftol": config.ftol, "gtol": config.gtol})
            with torch.no_grad():
                state = ansatz.state(torch.tensor(fit.x, dtype=torch.float64)).numpy()
            psi = state[indices]
            energy = float(np.vdot(psi, hs @ psi).real)
            lower_weight = float(np.sum(np.abs(lower_basis.conj().T @ psi)**2))
            objective_value = energy + penalty*lower_weight
            record = {"attempt": attempt, "optimizer_success": bool(fit.success),
                      "message": str(fit.message), "iterations": int(fit.nit),
                      "evaluations": int(fit.nfev), "energy": energy,
                      "objective": objective_value, "lower_eigenspace_weight": lower_weight}
            attempts.append(record)
            if best is None or objective_value < best[0]:
                best = objective_value, state, fit.x.copy(), record
        except FloatingPointError as exc:
            attempts.append({"attempt": attempt, "optimizer_success": False, "error": str(exc)})
        histories.append(history)
    if best is None:
        raise RuntimeError("All optimization attempts failed to produce finite states.")
    _, state, parameters, best_attempt = best
    psi = state[indices]
    energy = best_attempt["energy"]
    variance = max(0.0, float(np.vdot(H @ state, H @ state).real-energy**2))
    fidelity = fidelity_to_subspace(psi, target_basis)
    ed_state = np.zeros_like(state)
    ed_state[indices] = target_basis[:, 0]
    summary = {
        "config": asdict(config), "package_version": __version__,
        "environment": {"python": platform.python_version(), "platform": platform.system(),
                        "numpy": np.__version__, "scipy": scipy.__version__, "torch": torch.__version__,
                        "device": "cpu", "dtype": "complex128"},
        "sector": {"type": "fixed_magnon_number" if config.ansatz == "xxx" else "down_spin_parity",
                   "value": config.magnons if config.ansatz == "xxx" else config.magnons % 2,
                   "dimension": len(indices)},
        "reference": "ED eigenspace at requested index within the accessible symmetry sector",
        "target_energy": float(target_energy), "target_degeneracy": int(target_mask.sum()),
        "energy": energy, "energy_error": float(energy-target_energy),
        "energy_variance": variance, "eigenspace_fidelity": fidelity,
        "lower_eigenspace_weight": best_attempt["lower_eigenspace_weight"],
        "deflation": "exact ED lower eigenspaces" if lower_mask.any() else "none",
        "penalty": penalty if lower_mask.any() else 0.0,
        "best_attempt": best_attempt["attempt"], "optimizer_success": best_attempt["optimizer_success"],
        "elapsed_seconds": time.perf_counter()-started,
        "entropy_nats": [entanglement_entropy(state, config.length, cut) for cut in range(1, config.length)],
        "ed_reference_entropy_nats": [entanglement_entropy(ed_state, config.length, cut) for cut in range(1, config.length)],
        "entropy_note": "ED curve uses one eigenvector; it is not basis-invariant at degeneracy.",
        "attempts": attempts,
    }
    arrays = {"state": state, "parameters": parameters, "sector_indices": indices,
              "sector_eigenvalues": eigenvalues, "target_basis_sector": target_basis}
    return summary, arrays, histories

