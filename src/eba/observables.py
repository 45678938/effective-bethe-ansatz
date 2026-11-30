import numpy as np


def fidelity_to_subspace(state, basis):
    """Squared overlap with an orthonormal eigenspace (basis vectors are columns)."""
    state = np.asarray(state, dtype=complex)
    norm = np.vdot(state, state).real
    if norm <= 0 or not np.isfinite(norm):
        raise ValueError("State must have finite nonzero norm.")
    return float(np.clip(np.sum(np.abs(basis.conj().T @ state)**2)/norm, 0, 1))


def entanglement_entropy(state, length, cut):
    """Von Neumann entropy of the first cut sites, natural logarithm (nats)."""
    if not 1 <= cut < length:
        raise ValueError("cut must lie between 1 and length-1.")
    psi = np.asarray(state, dtype=complex)
    norm = np.linalg.norm(psi)
    if norm == 0 or not np.isfinite(norm):
        raise ValueError("State must have finite nonzero norm.")
    s = np.linalg.svd((psi/norm).reshape(2**cut, 2**(length-cut)), compute_uv=False)
    p = s*s
    p = p[p > 1e-15]
    return float(-np.sum(p*np.log(p)))

