"""Pauli-normalized periodic Hamiltonians in the |up>, |down> basis."""
from functools import lru_cache

import numpy as np
from scipy import sparse

PAULI = {
    "x": np.array([[0, 1], [1, 0]], dtype=complex),
    "y": np.array([[0, -1j], [1j, 0]], dtype=complex),
    "z": np.diag([1, -1]).astype(complex),
}


def validate_length(length: int) -> None:
    if type(length) is not int or length < 4 or length > 10 or length % 2:
        raise ValueError("The dense benchmark supports even lengths 4, 6, 8, 10.")


@lru_cache(maxsize=120)
def site_operator(axis: str, site: int, length: int):
    """Zero-based site; site 0 is the leftmost (most significant) tensor factor."""
    return sparse.kron(
        sparse.eye(2**site, format="csr"),
        sparse.kron(PAULI[axis], sparse.eye(2 ** (length-site-1), format="csr")),
        format="csr",
    )


def hamiltonian(length: int, model="weak", strength=0.0, delta=1.0):
    """Return CSR matrix. Strong-field sign exactly follows the supplied notebooks.

    weak:   sum sigma_n.sigma_(n+1) + strength * sum sigma_n.sigma_(n+2)
    strong: sum sigma_n.sigma_(n+1) - strength * sum (-1)^(n+1) sigma_n^z
    xxz:    sum XX + YY + delta * ZZ

    n is zero-based here; the original notebooks index sites from one.
    """
    validate_length(length)
    if model not in {"weak", "strong", "xxz"}:
        raise ValueError(f"Unknown model: {model}")
    if not np.isfinite([strength, delta]).all():
        raise ValueError("Hamiltonian parameters must be finite.")
    if model != "xxz" and delta != 1.0:
        raise ValueError("delta applies only to the xxz model in this benchmark.")
    if model == "xxz" and strength != 0.0:
        raise ValueError("Use delta, not strength, for the xxz model.")
    size = 2**length
    H = sparse.csr_matrix((size, size), dtype=complex)
    for n in range(length):
        for axis in "xyz":
            a = site_operator(axis, n, length)
            H += (delta if axis == "z" else 1) * a @ site_operator(axis, (n+1) % length, length)
            if model == "weak":
                H += strength * a @ site_operator(axis, (n+2) % length, length)
        if model == "strong":
            H -= strength * (-1)**(n+1) * site_operator("z", n, length)
    return H


def sector_indices(length, magnons, ansatz):
    """XXX preserves down-spin count; generalized B operators preserve its parity."""
    counts = np.array([i.bit_count() for i in range(2**length)])
    return np.flatnonzero(counts == magnons if ansatz == "xxx" else counts % 2 == magnons % 2)

