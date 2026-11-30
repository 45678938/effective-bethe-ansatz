"""Differentiable off-shell Bethe states using the notebooks' local L operator.

The generalized coefficient family is called `extended` rather than asserting
that every independently optimized alpha/beta/gamma obeys Yang--Baxter constraints.
"""
import numpy as np
import torch

ANSATZE = ("xxx", "extended", "inhomogeneous")


class BetheAnsatz:
    def __init__(self, length, magnons, kind="xxx"):
        if kind not in ANSATZE:
            raise ValueError(f"Unknown ansatz: {kind}")
        if not isinstance(magnons, int) or not 1 <= magnons <= length:
            raise ValueError("magnons must be an integer between 1 and length.")
        self.length, self.magnons, self.kind = length, magnons, kind
        self.dtype = torch.complex128
        self.x = torch.tensor([[0, 1], [1, 0]], dtype=self.dtype)
        self.y = torch.tensor([[0, -1j], [1j, 0]], dtype=self.dtype)
        self.z = torch.tensor([[1, 0], [0, -1]], dtype=self.dtype)
        self.perms = [[s] + [a for a in range(length) if a != s] for s in range(length)]
        self.inverses = [np.argsort(p).tolist() for p in self.perms]

    @property
    def n_parameters(self):
        return 2*self.magnons + (2*self.length if self.kind == "inhomogeneous" else 0) + (6 if self.kind != "xxx" else 0)

    @property
    def bounds(self):
        return [(-3.0, 3.0)] * (2*self.magnons) + [(-5.0, 5.0)] * (self.n_parameters-2*self.magnons)

    def unpack(self, params):
        if params.ndim != 1 or params.numel() != self.n_parameters:
            raise ValueError(f"Expected {self.n_parameters} real parameters.")
        pairs = params.reshape(-1, 2)
        values = torch.complex(pairs[:, 0], pairs[:, 1])
        roots = values[:self.magnons]
        offset = self.magnons
        theta = torch.zeros(self.length, dtype=self.dtype)
        if self.kind == "inhomogeneous":
            theta = values[offset:offset+self.length]
            offset += self.length
        coeffs = torch.ones(3, dtype=self.dtype) if self.kind == "xxx" else values[offset:offset+3]
        return roots, theta, coeffs

    def initial_parameters(self, rng):
        """Seeded, bounded starts; deliberately differs from old clipped N(-100,100)."""
        params = rng.normal(0, 0.45, self.n_parameters)
        # Spread roots around the real axis without initializing a singular root at zero.
        params[:2*self.magnons:2] = np.linspace(-0.65, 0.65, self.magnons) + rng.normal(0, 0.25, self.magnons)
        params[1:2*self.magnons:2] *= 0.25
        if self.kind == "inhomogeneous":
            params[2*self.magnons:2*(self.magnons+self.length)] *= 0.25
        if self.kind != "xxx":
            params[-6:] = np.tile([1.0, 0.0], 3) + rng.normal(0, 0.1, 6)
        return params

    def _apply(self, op, site, vector):
        local = vector.reshape([2]*self.length).permute(self.perms[site]).reshape(2, -1)
        return (op @ local).reshape([2]*self.length).permute(self.inverses[site]).reshape(-1)

    def b_action(self, root, vector, theta, coefficients):
        """Apply the B block of L_(L-1)...L_0, propagating its second column."""
        alpha, beta, gamma = coefficients
        v12, v22 = torch.zeros_like(vector), vector
        for site in range(self.length):
            u = root + theta[site]  # Preserve u + theta convention in supplied code.
            n12 = u*v12 + 0.5j*gamma*self._apply(self.z, site, v12)
            n12 = n12 + 0.5j*(alpha*self._apply(self.x, site, v22) - 1j*beta*self._apply(self.y, site, v22))
            n22 = 0.5j*(alpha*self._apply(self.x, site, v12) + 1j*beta*self._apply(self.y, site, v12))
            n22 = n22 + u*v22 - 0.5j*gamma*self._apply(self.z, site, v22)
            v12, v22 = n12, n22
        return v12

    def state(self, params):
        roots, theta, coefficients = self.unpack(params)
        psi = torch.zeros(2**self.length, dtype=self.dtype)
        psi[0] = 1
        for root in roots:
            psi = self.b_action(root, psi, theta, coefficients)
            norm = torch.linalg.vector_norm(psi)
            if not torch.isfinite(norm).item() or norm.item() < 1e-14:
                raise FloatingPointError("Zero or non-finite Bethe vector; try another start.")
            psi = psi / norm
        return psi

