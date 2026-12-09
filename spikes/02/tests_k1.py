"""SPIKE-02 step 2 - the tests, written BEFORE the kernel exists.

Plain python3, no pytest (D-82: installing a test runner would change the
environment inside a measurement window). Thrown away with the kernel.

What this file does TODAY, with no Triton written:
  A. proves the derivation of step 1 against PyTorch's own autograd
  B. proves the suite REJECTS five deliberately wrong kernels (Rule 2)
  C. names the one shape on which it is provably blind

Run:  python3 spikes/02/tests_k1.py
      K1_DEV=cpu python3 spikes/02/tests_k1.py     # no GPU needed for A-C
"""
import os
os.environ.setdefault("TRITON_DEFAULT_FP_FUSION", "1")   # F338, R22, setup.sh

import torch

DEV  = os.environ.get("K1_DEV", "cuda")
DT   = torch.float64            # gradcheck needs double; F343 needs a seed
EPS  = 1e-6
TOL  = 1e-10                    # fp64 agreement; a real defect misses by >1e-3

# ----------------------------------------------------------------- the oracle
def k1_ref(x, r, w, eps=EPS):
    """Plain PyTorch. THIS IS THE DEFINITION. Nothing else is."""
    h   = x + r
    s   = (h * h).mean(dim=-1, keepdim=True)
    rho = torch.rsqrt(s + eps)
    return (h * rho) * w, h

# ------------------------------------------- five deliberately wrong kernels
def wrong_axis(x, r, w, eps=EPS):
    h = x + r
    s = (h * h).mean(dim=0, keepdim=True)              # reduces over ROWS
    return (h * torch.rsqrt(s + eps)) * w, h

def wrong_layernorm(x, r, w, eps=EPS):
    h  = x + r
    hc = h - h.mean(dim=-1, keepdim=True)              # RMSNorm has NO mean sub
    s  = (hc * hc).mean(dim=-1, keepdim=True)
    return (hc * torch.rsqrt(s + eps)) * w, h

def wrong_eps_outside(x, r, w, eps=EPS):
    h = x + r
    s = (h * h).mean(dim=-1, keepdim=True)
    return (h / (torch.sqrt(s) + eps)) * w, h          # eps AFTER the sqrt

def wrong_scale_first(x, r, w, eps=EPS):
    h  = x + r
    hw = h * w                                         # w BEFORE normalising
    s  = (hw * hw).mean(dim=-1, keepdim=True)
    return hw * torch.rsqrt(s + eps), h

def wrong_sum_not_mean(x, r, w, eps=EPS):
    h = x + r
    s = (h * h).sum(dim=-1, keepdim=True)              # missing the 1/N
    return (h * torch.rsqrt(s + eps)) * w, h

WRONG = [wrong_axis, wrong_layernorm, wrong_eps_outside,
         wrong_scale_first, wrong_sum_not_mean]

# ------------------------------------------------------------------- shapes
# Each entry earns its place. The last one is a LABELLED BLIND SPOT.
SHAPES = [
    ((4, 8),   "M != N, the ordinary case"),
    ((8, 8),   "M == N: no shape error is possible, so only numbers catch it"),
    ((1, 8),   "one row: the cross-row dw reduction degenerates"),
    ((8, 1),   "N == 1: the degenerate normalisation"),
    ((3, 257), "N not a power of two and past one block: the mask must be right"),
    ((1, 1),   "BLIND: row and column reductions are the same number here"),
]

def inputs(shape, seed=0):
    torch.manual_seed(seed)
    M, N = shape
    x = torch.randn(M, N, dtype=DT, device=DEV, requires_grad=True)
    r = torch.randn(M, N, dtype=DT, device=DEV, requires_grad=True)
    w = torch.randn(N,    dtype=DT, device=DEV, requires_grad=True)
    torch.manual_seed(seed + 1000)
    dy = torch.randn(M, N, dtype=DT, device=DEV)
    return x, r, w, dy

def grads(fn, shape, seed=0, eps=EPS):
    x, r, w, dy = inputs(shape, seed)
    y, _ = fn(x, r, w, eps)
    y.backward(dy)
    return y.detach(), x.grad.clone(), r.grad.clone(), w.grad.clone()

# ------------------------------- A. the derivation, proved against autograd
def closed_form(x, r, w, dy, eps=EPS):
    """The boxed result of step 1, written straight from the page."""
    h     = x + r
    s     = (h * h).mean(dim=-1, keepdim=True)
    rho   = torch.rsqrt(s + eps)
    yhat  = h * rho
    dyhat = dy * w
    c     = (dyhat * yhat).mean(dim=-1, keepdim=True)
    dh    = rho * (dyhat - yhat * c)
    dw    = (dy * yhat).sum(dim=0)
    return dh, dw

def check_derivation():
    print("A. the derivation of step 1 against autograd")
    worst = 0.0
    for shape, why in SHAPES:
        x, r, w, dy = inputs(shape)
        _, dx, dr, dw = grads(k1_ref, shape)
        dh_f, dw_f = closed_form(x, r, w, dy)
        e = max((dx - dh_f).abs().max().item(),
                (dr - dh_f).abs().max().item(),
                (dw - dw_f).abs().max().item())
        same = (dx - dr).abs().max().item()     # dx == dr is a derived claim
        worst = max(worst, e)
        print(f"   {str(shape):9s} max|closed-autograd| {e:.2e}   max|dx-dr| {same:.2e}")
        assert e < TOL,    f"DERIVATION WRONG at {shape}: {e:.3e}"
        assert same == 0.0, f"dx != dr at {shape}: {same:.3e}"
    print(f"   PASS - worst disagreement {worst:.2e}, and dx == dr exactly everywhere")

def check_degenerate():
    print("B. N == 1 with eps == 0: the row is scale-free, so dh must vanish")
    _, dx, _, _ = grads(k1_ref, (8, 1), eps=0.0)
    m = dx.abs().max().item()
    print(f"   max|dx| {m:.2e}")
    assert m < TOL, f"dh did not vanish: {m:.3e}"
    print("   PASS")

def check_gradcheck():
    print("C. torch.autograd.gradcheck on the reference")
    # SHAPES[:4] only: gradcheck perturbs every input element twice, so
    # (3, 257) costs ~1,800 perturbations for no new Jacobian structure.
    for shape, _ in SHAPES[:4]:
        x, r, w, _ = inputs(shape)
        ok = torch.autograd.gradcheck(lambda a, b, c: k1_ref(a, b, c)[0],
                                      (x, r, w), eps=1e-6, atol=1e-8)
        print(f"   {str(shape):9s} gradcheck {ok}")
        assert ok
    print("   PASS - the oracle is gradcheckable, so a later failure is the kernel's")

# ------------------- D. the suite must REJECT every wrong kernel (Rule 2)
def check_rejects():
    print("D. does this suite reject a wrong kernel? (Rule 2)")
    blind = []
    for fn in WRONG:
        caught_on, missed_on = [], []
        for shape, _ in SHAPES:
            ref = grads(k1_ref, shape)
            try:
                bad = grads(fn, shape)
            except Exception as exc:
                caught_on.append(f"{shape}:raised({type(exc).__name__})")
                continue
            diff = max((a - b).abs().max().item() for a, b in zip(ref, bad))
            (caught_on if diff > TOL else missed_on).append(f"{shape}:{diff:.1e}")
        status = "REJECTED" if caught_on else "*** NOT REJECTED ***"
        print(f"   {fn.__name__:20s} {status}")
        print(f"        caught on {len(caught_on)}/{len(SHAPES)}: {' '.join(caught_on)}")
        if missed_on:
            print(f"        MISSED on: {' '.join(missed_on)}")
            blind.append((fn.__name__, missed_on))
        assert caught_on, f"{fn.__name__} passes this suite: the suite is the defect"
    print("   PASS - every wrong kernel is rejected by at least one shape")
    if blind:
        print("   Shapes that could NOT tell a wrong kernel apart, recorded on purpose:")
        for name, shapes in blind:
            print(f"        {name}: {' '.join(shapes)}")

# ------------------- E. the kernel, when step 3 has written it ------------
def check_kernel():
    print("E. the Triton kernel against the oracle")
    try:
        from k1_triton import k1_triton          # written at step 3
    except ImportError:
        print("   SKIPPED - spikes/02/k1_triton.py does not exist yet (step 3)")
        return False
    if DEV != "cuda":
        print("   SKIPPED - the kernel needs K1_DEV=cuda")
        return False
    names = ("y", "dx", "dr", "dw")
    for shape, why in SHAPES:
        ref = grads(k1_ref, shape)
        got = grads(k1_triton, shape)
        worst = [(n, (a - b).abs().max().item())
                 for n, a, b in zip(names, ref, got)]
        bad = [f"{n} {e:.2e}" for n, e in worst if e > TOL]
        print(f"   {str(shape):9s} " +
              ("  ".join(f"{n} {e:.1e}" for n, e in worst)) +
              ("   <-- FAIL" if bad else ""))
        assert not bad, f"kernel disagrees at {shape}: {', '.join(bad)}"

    x, r, w, _ = inputs(SHAPES[0][0])
    ok = torch.autograd.gradcheck(lambda a, b, c: k1_triton(a, b, c)[0],
                                  (x, r, w), eps=1e-6, atol=1e-8)
    print(f"   gradcheck {ok}")
    assert ok

    # The dw partial buffer was chosen over atomics FOR DETERMINISM (step 1).
    # That choice is a claim, so it gets a test.
    runs = [grads(k1_triton, SHAPES[0][0])[3] for _ in range(2)]
    bits = torch.equal(runs[0], runs[1])
    print(f"   dw bit-for-bit identical across two runs: {bits}")
    assert bits, "dw is not deterministic: the partial-buffer claim is false"
    print("   PASS")
    return True


if __name__ == "__main__":
    print(f"device {DEV} \u00b7 dtype {DT} \u00b7 eps {EPS} \u00b7 tol {TOL}")
    print(f"fp fusion {os.environ.get('TRITON_DEFAULT_FP_FUSION')!r}\n")
    check_derivation(); print()
    check_degenerate(); print()
    check_gradcheck(); print()
    check_rejects(); print()
    ran_kernel = check_kernel()
    n = 5 if ran_kernel else 4
    print(f"\nPASSED {n}/{n} SECTIONS" +
          ("" if ran_kernel else "  (E skipped: no kernel yet)"))
