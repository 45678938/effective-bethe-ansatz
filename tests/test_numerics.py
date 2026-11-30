"""Physics and regression checks independent of optimizer success flags."""
import ast
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
import torch
from scipy.linalg import eigh

from eba.ansatz import BetheAnsatz
from eba.models import hamiltonian, sector_indices
from eba.observables import entanglement_entropy, fidelity_to_subspace
from eba.solver import RunConfig, run

ROOT = Path(__file__).resolve().parents[1]


def original_definitions(notebook_id):
    catalog = json.loads((ROOT/'docs/notebooks.json').read_text(encoding='utf-8'))
    path = next(r['project_path'] for r in catalog if r['id'] == notebook_id)
    nb = json.loads((ROOT/path).read_text(encoding='utf-8'))
    code = '\n\n'.join(''.join(c['source']) for c in nb['cells'] if c['cell_type'] == 'code')
    tree = ast.parse(code)
    # Only definitions/imports and the two required Pauli dictionaries; never run
    # the original optimization blocks, print cells, or warning suppression.
    keep = []
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef)):
            keep.append(node)
        elif isinstance(node, ast.Assign) and all(isinstance(t, ast.Name) and t.id in {'pauli_matrices', 'pauli_matrices_sparse'} for t in node.targets):
            keep.append(node)
    ns = {'__name__': '_reference_notebook_'}
    exec(compile(ast.Module(body=keep, type_ignores=[]), path, 'exec'), ns)
    return ns


@pytest.mark.parametrize('model,nbid', [('weak', 'nb18'), ('strong', 'nb12'), ('xxz', 'nb42')])
def test_hamiltonian_matches_original(model, nbid):
    old = original_definitions(nbid)
    if model == 'weak':
        reference = old['build_full_hamiltonian'](4, delta=1, lambda_val=0.23)
        actual = hamiltonian(4, model, strength=0.23)
    elif model == 'strong':
        reference = old['build_full_hamiltonian_sparse'](4, delta=1, Q=np.pi, h=0.23)
        actual = hamiltonian(4, model, strength=0.23)
    else:
        reference = old['xxz_hamiltonian'](4, delta=1.3)
        actual = hamiltonian(4, model, delta=1.3)
    np.testing.assert_allclose(actual.toarray(), reference.toarray(), atol=1e-14)
    np.testing.assert_allclose(actual.toarray(), actual.toarray().conj().T, atol=1e-14)


@pytest.mark.parametrize('kind,nbid', [('xxx','nb18'), ('extended','nb04'), ('inhomogeneous','nb51')])
def test_bethe_state_matches_original(kind, nbid):
    old = original_definitions(nbid)
    ansatz = BetheAnsatz(4, 2, kind)
    params = torch.tensor(ansatz.initial_parameters(np.random.default_rng(17)), dtype=torch.float64)
    u, theta, coeffs = ansatz.unpack(params)
    I, x, y, z, plus, minus = old['local_ops'](dtype=torch.complex128)
    perms, inverse = old['precompute_perms'](4)
    if kind == 'xxx':
        ref = old['bethe_state_multilayer'](params.reshape(-1,2),4,I,z,plus,minus,perms,inverse)
    elif kind == 'extended':
        ref = old['bethe_state_multilayer'](u,4,I,x,y,z,perms,inverse,*coeffs)
    else:
        ref = old['bethe_state_multilayer'](u,4,I,x,y,z,perms,inverse,*coeffs,theta)
    actual = ansatz.state(params)
    assert abs(torch.vdot(ref,actual).abs().item()**2 - 1) < 1e-12


@pytest.mark.parametrize('kind', ['xxx', 'extended', 'inhomogeneous'])
def test_autograd_matches_finite_difference(kind):
    ansatz = BetheAnsatz(4,2,kind)
    p = ansatz.initial_parameters(np.random.default_rng(123))
    H = torch.tensor(hamiltonian(4,'strong',strength=0.2).toarray(),dtype=torch.complex128)
    def energy(values):
        state=ansatz.state(values)
        return torch.vdot(state,H@state).real
    x=torch.tensor(p,dtype=torch.float64,requires_grad=True)
    energy(x).backward()
    analytic=x.grad.numpy()
    finite=np.zeros_like(p)
    for j in range(len(p)):
        plus,minus=p.copy(),p.copy()
        plus[j]+=1e-6
        minus[j]-=1e-6
        finite[j]=(energy(torch.tensor(plus)).item()-energy(torch.tensor(minus)).item())/2e-6
    np.testing.assert_allclose(analytic,finite,atol=2e-6,rtol=2e-5)


@pytest.mark.parametrize('kind', ['xxx','extended','inhomogeneous'])
def test_ansatz_symmetry_support(kind):
    ansatz=BetheAnsatz(6,2,kind)
    psi=ansatz.state(torch.tensor(ansatz.initial_parameters(np.random.default_rng(1)))).numpy()
    indices=sector_indices(6,2,kind)
    assert abs(np.linalg.norm(psi)-1) < 1e-12
    outside=np.ones(len(psi),dtype=bool)
    outside[indices]=False
    assert np.linalg.norm(psi[outside]) < 1e-12


def test_known_xxx_and_manuscript_weak_energy():
    assert eigh(hamiltonian(4,'xxz').toarray(),eigvals_only=True)[0] == pytest.approx(-8)
    assert eigh(hamiltonian(4,'weak',strength=0.1).toarray(),eigvals_only=True)[0] == pytest.approx(-7.6)


def test_entropy_and_degenerate_fidelity():
    bell=np.array([1,0,0,1],dtype=complex)/np.sqrt(2)
    assert entanglement_entropy(bell,2,1) == pytest.approx(np.log(2))
    assert entanglement_entropy(np.array([1,0,0,0]),2,1) == pytest.approx(0)
    basis=np.eye(4)[:,:2]
    state=np.array([1,1j,0,0])/np.sqrt(2)
    rotation=np.array([[1,1],[-1,1]])/np.sqrt(2)
    assert fidelity_to_subspace(state,basis) == pytest.approx(1)
    assert fidelity_to_subspace(state,basis@rotation) == pytest.approx(1)


def test_seeded_l4_ground_optimization():
    summary, arrays, histories=run(RunConfig(length=4,attempts=2,maxiter=150,seed=42))
    assert abs(summary['energy']+7.6) < 1e-6
    assert summary['eigenspace_fidelity'] > 0.999999
    assert summary['energy_variance'] < 1e-5
    assert histories and arrays['state'].shape == (16,)


def test_exact_deflation_and_sector_reference():
    summary,_,_=run(RunConfig(length=4,magnons=1,level=1,attempts=2,maxiter=100,seed=42))
    assert summary['deflation'] == 'exact ED lower eigenspaces'
    assert summary['target_degeneracy'] == 2
    assert summary['eigenspace_fidelity'] > 0.9999
    assert summary['lower_eigenspace_weight'] < 1e-6


@pytest.mark.parametrize('kwargs', [{'length':3},{'length':12},{'attempts':0},{'seed':-1},{'magnons':0},{'level':-1},{'ftol':float('nan')}])
def test_invalid_config(kwargs):
    with pytest.raises(ValueError):
        RunConfig(**kwargs).validate()


def test_original_assets_unchanged():
    manifest=json.loads((ROOT/'provenance/source_manifest.json').read_text(encoding='utf-8'))
    assert len(manifest)==76
    for item in manifest:
        assert hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256']

