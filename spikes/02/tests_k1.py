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


def eps_t(eps=None):
    """A 0-d fp64 TENSOR, never a Python float.

    A Python float reaches a Triton kernel as fp32, and `s + float32(1e-6)`
    perturbs the normalisation by about 1e-14 relative - four orders INSIDE
    TOL, so the suite would pass a kernel running fp64 everywhere but at eps.
    F345's class: a defect the tests cannot see. One tl.load closes it.
    """
    if torch.is_tensor(eps):
        return eps
    return torch.tensor(EPS if eps is None else eps, dtype=DT, device=DEV)


def assert_eps_contract(e, ref):
    """The harness must HAND the implementation a conforming eps, not hope it
    converts one. The reference functions call eps_t() internally; a Triton
    kernel need not, and a kernel with its own `eps=1e-6` float default would
    silently run fp32 at the normalisation - inside TOL, so invisible (F345's
    class). Checked here so the harness enforces the contract it exists for.
    """
    if not torch.is_tensor(e):
        raise AssertionError(f"eps is {type(e).__name__}, not a tensor")
    if e.dim() != 0:
        raise AssertionError(f"eps has {e.dim()} dimensions, want 0")
    if e.dtype is not DT:
        raise AssertionError(f"eps dtype is {e.dtype}, want {DT}")
    if e.device != ref.device:
        raise AssertionError(f"eps on {e.device}, inputs on {ref.device}")
    return e


# ----------------------------------------------------------------- the oracle
def k1_ref(x, r, w, eps=None):
    """Plain PyTorch. THIS IS THE DEFINITION. Nothing else is.

    Two outputs. 12A fixes the surface as `-> (out, h)` and 11D says what h is
    for: the block carries it to the next sublayer. So h takes its own incoming
    gradient g_h, and because h = x + r the add's Jacobian is the identity -
    g_h reaches dx and dr unscaled, as a bare additive term.
    """
    eps = eps_t(eps)
    h   = x + r
    s   = (h * h).mean(dim=-1, keepdim=True)
    rho = torch.rsqrt(s + eps)
    return (h * rho) * w, h

# ------------------------------------------- five deliberately wrong kernels
def wrong_axis(x, r, w, eps=None):
    eps = eps_t(eps)
    h = x + r
    s = (h * h).mean(dim=0, keepdim=True)              # reduces over ROWS
    return (h * torch.rsqrt(s + eps)) * w, h

def wrong_layernorm(x, r, w, eps=None):
    eps = eps_t(eps)
    h  = x + r
    hc = h - h.mean(dim=-1, keepdim=True)              # RMSNorm has NO mean sub
    s  = (hc * hc).mean(dim=-1, keepdim=True)
    return (hc * torch.rsqrt(s + eps)) * w, h

def wrong_eps_outside(x, r, w, eps=None):
    eps = eps_t(eps)
    h = x + r
    s = (h * h).mean(dim=-1, keepdim=True)
    return (h / (torch.sqrt(s) + eps)) * w, h          # eps AFTER the sqrt

def wrong_scale_first(x, r, w, eps=None):
    eps = eps_t(eps)
    h  = x + r
    hw = h * w                                         # w BEFORE normalising
    s  = (hw * hw).mean(dim=-1, keepdim=True)
    return hw * torch.rsqrt(s + eps), h

def wrong_sum_not_mean(x, r, w, eps=None):
    eps = eps_t(eps)
    h = x + r
    s = (h * h).sum(dim=-1, keepdim=True)              # missing the 1/N
    return (h * torch.rsqrt(s + eps)) * w, h


# ------------- the hand-written backward: STEP 3's TEMPLATE ----------------
# Step 3 swaps the torch ops here for Triton kernels and changes nothing else.
# Returns one gradient per forward input: (dx, dr, dw, None) - None for eps.
# ctx.set_materialize_grads(False) is deliberately NOT called, so PyTorch
# hands back a zeros tensor for an unused output and `+ g_h` needs no branch.

class _K1Function(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x, r, w, eps):
        eps = eps_t(eps)
        h   = x + r
        s   = (h * h).mean(dim=-1, keepdim=True)
        rho = torch.rsqrt(s + eps)
        out = (h * rho) * w
        ctx.save_for_backward(h, rho, w)     # yhat is recomputed, never saved
        return out, h

    @staticmethod
    def backward(ctx, g_out, g_h):
        h, rho, w = ctx.saved_tensors
        yhat  = h * rho
        dyhat = g_out * w
        c     = (dyhat * yhat).mean(dim=-1, keepdim=True)
        dh    = rho * (dyhat - yhat * c) + g_h
        dw    = (g_out * yhat).sum(dim=0)
        return dh, dh, dw, None


class _K1DropsGh(torch.autograd.Function):
    """The SIXTH wrong kernel: everything right except the g_h term.

    This mutation cannot be written in plain PyTorch - torch's autograd routes
    both output paths automatically - so it needs a hand-written backward,
    which is exactly why the old suite could not catch it (F345).
    """
    @staticmethod
    def forward(ctx, x, r, w, eps):
        eps = eps_t(eps)
        h   = x + r
        s   = (h * h).mean(dim=-1, keepdim=True)
        rho = torch.rsqrt(s + eps)
        ctx.save_for_backward(h, rho, w)
        return (h * rho) * w, h

    @staticmethod
    def backward(ctx, g_out, g_h):
        h, rho, w = ctx.saved_tensors
        yhat  = h * rho
        dyhat = g_out * w
        c     = (dyhat * yhat).mean(dim=-1, keepdim=True)
        dh    = rho * (dyhat - yhat * c)          # <-- g_h dropped
        dw    = (g_out * yhat).sum(dim=0)
        return dh, dh, dw, None


def k1_fn(x, r, w, eps=None):
    return _K1Function.apply(x, r, w, eps_t(eps))


def wrong_drops_gh(x, r, w, eps=None):
    return _K1DropsGh.apply(x, r, w, eps_t(eps))


WRONG = [wrong_axis, wrong_layernorm, wrong_eps_outside,
         wrong_scale_first, wrong_sum_not_mean, wrong_drops_gh]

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
    torch.manual_seed(seed + 2000)
    dh = torch.randn(M, N, dtype=DT, device=DEV)
    return x, r, w, dy, dh

def grads(fn, shape, seed=0, eps=None, gh_scale=1.0):
    """Backprop from BOTH outputs.

    F345: the old version did `y, _ = fn(...)` then `y.backward(dy)`, so g_h
    was zero in every test and a kernel that drops the g_h term passed the
    whole suite. gh_scale=0.0 restores the old single-output behaviour, which
    section B needs: the vanishing gradient at N=1 is a property of the
    NORMALISATION's Jacobian, not a claim about the auxiliary output.
    """
    x, r, w, dy, dh = inputs(shape, seed)
    eps_arg = assert_eps_contract(eps_t(eps), x)
    y, h = fn(x, r, w, eps_arg)
    ((y * dy).sum() + (h * dh * gh_scale).sum()).backward()
    return y.detach(), x.grad.clone(), r.grad.clone(), w.grad.clone()

# ------------------------------- A. the derivation, proved against autograd
def closed_form(x, r, w, dy, g_h, eps=None):
    """The boxed result of step 1, written straight from the page.

    dh = rho * (dyhat - yhat * c) + g_h      <- the g_h term is 12C's, and it
    dx = dr = dh                                is multiplied by nothing, which
    dw = sum_rows(g_out * yhat)                 is why it is easy to omit.
    """
    eps   = eps_t(eps)
    h     = x + r
    s     = (h * h).mean(dim=-1, keepdim=True)
    rho   = torch.rsqrt(s + eps)
    yhat  = h * rho
    dyhat = dy * w
    c     = (dyhat * yhat).mean(dim=-1, keepdim=True)
    dh    = rho * (dyhat - yhat * c) + g_h
    dw    = (dy * yhat).sum(dim=0)
    return dh, dw

def check_derivation():
    print("A. the derivation of step 1 against autograd")
    worst = 0.0
    for shape, why in SHAPES:
        x, r, w, dy, g_h = inputs(shape)
        _, dx, dr, dw = grads(k1_ref, shape)
        dh_f, dw_f = closed_form(x, r, w, dy, g_h)
        e = max((dx - dh_f).abs().max().item(),
                (dr - dh_f).abs().max().item(),
                (dw - dw_f).abs().max().item())
        same = (dx - dr).abs().max().item()     # dx == dr is a derived claim
        worst = max(worst, e)
        print(f"   {str(shape):9s} max|closed-autograd| {e:.2e}   max|dx-dr| {same:.2e}")
        assert e < TOL,    f"DERIVATION WRONG at {shape}: {e:.3e}"
        assert same == 0.0, f"dx != dr at {shape}: {same:.3e}"
    print(f"   PASS - worst disagreement {worst:.2e}, and dx == dr exactly everywhere")

def check_handwritten():
    print("A2. the hand-written backward (step 3's template) against autograd")
    names = ("y", "dx", "dr", "dw")
    worst = 0.0
    for shape, _ in SHAPES:
        ref, got = grads(k1_ref, shape), grads(k1_fn, shape)
        e = [(n, (a - b).abs().max().item()) for n, a, b in zip(names, ref, got)]
        worst = max(worst, max(v for _, v in e))
        print(f"   {str(shape):9s} " + "  ".join(f"{n} {v:.1e}" for n, v in e))
        bad = [n for n, v in e if v > TOL]
        assert not bad, f"hand-written backward wrong at {shape}: {bad}"
    print(f"   PASS - worst {worst:.2e}. The interface step 3 implements is proved")


def check_degenerate():
    print("B. N == 1 with eps == 0: the row is scale-free, so dh must vanish")
    _, dx, _, _ = grads(k1_ref, (8, 1), eps=0.0, gh_scale=0.0)
    m = dx.abs().max().item()
    print(f"   max|dx| {m:.2e}")
    assert m < TOL, f"dh did not vanish: {m:.3e}"
    print("   PASS")

def check_gradcheck():
    print("C. torch.autograd.gradcheck on the reference")
    # SHAPES[:4] only: gradcheck perturbs every input element twice, so
    # (3, 257) costs ~1,800 perturbations for no new Jacobian structure.
    for shape, _ in SHAPES[:4]:
        x, r, w, _, _ = inputs(shape)
        # BOTH outputs: gradcheck accepts a tuple and checks every one of them.
        # Returning [0] alone left the g_h path unexercised here too (F345).
        e = assert_eps_contract(eps_t(), x)
        ok = torch.autograd.gradcheck(lambda a, b, c: k1_ref(a, b, c, e),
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

    x, r, w, _, _ = inputs(SHAPES[0][0])
    e = assert_eps_contract(eps_t(), x)
    ok = torch.autograd.gradcheck(lambda a, b, c: k1_triton(a, b, c, e),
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


def check_f345_evidence():
    """Proof that the OLD suite could not have caught the sixth mutation.

    The variable is isolated: k1_fn and wrong_drops_gh are the SAME
    hand-written backward differing in exactly one term, so with g_h = 0 the
    arithmetic is identical and any difference must be exactly zero. Comparing
    against k1_ref instead would mix in autograd's own rounding (~1e-16), which
    is what the first draft of this check wrongly asserted away.
    """
    print("D2. could the OLD single-output suite have caught wrong_drops_gh?")
    print("    k1_fn vs wrong_drops_gh - identical code but for the g_h term")
    for shape, _ in SHAPES:
        off = max((a - b).abs().max().item() for a, b in
                  zip(grads(k1_fn, shape, gh_scale=0.0),
                      grads(wrong_drops_gh, shape, gh_scale=0.0)))
        on  = max((a - b).abs().max().item() for a, b in
                  zip(grads(k1_fn, shape, gh_scale=1.0),
                      grads(wrong_drops_gh, shape, gh_scale=1.0)))
        print(f"   {str(shape):9s} g_h = 0: {off:.1e}   g_h != 0: {on:.1e}")
        assert off == 0.0, f"{shape}: expected bit-identical at g_h=0, got {off:.2e}"
        assert on > TOL,   f"{shape}: the term is not detected even with g_h on"
    print("   CONFIRMED - bit-identical with g_h = 0, and O(1) apart with it on.")
    print("   The old suite could not fail on it. F345 is evidenced, not asserted.")


def check_eps_contract():
    """Rule 2 applied to the check added above: an assertion nobody has seen
    fail is not a check. Each case below is a way the wrong eps reaches a
    kernel, and the fp32 one is the dangerous case - it is a silent 1e-14
    perturbation, four orders inside TOL."""
    print("F. does the eps contract check reject a wrong eps? (Rule 2)")
    ref = torch.zeros(1, dtype=DT, device=DEV)
    cases = [
        ("a Python float",      1e-6),
        ("a 1-d tensor",        torch.tensor([1e-6], dtype=DT, device=DEV)),
        ("an fp32 tensor",      torch.tensor(1e-6, dtype=torch.float32, device=DEV)),
        ("an fp64 0-d tensor",  eps_t()),
    ]
    for label, value in cases:
        try:
            assert_eps_contract(value, ref)
            verdict = "ACCEPTED"
        except AssertionError as exc:
            verdict = f"rejected - {exc}"
        print(f"   {label:20s} {verdict}")
        want_accept = label == "an fp64 0-d tensor"
        assert (verdict == "ACCEPTED") == want_accept, f"{label}: wrong verdict"
    print("   PASS - three wrong forms rejected, the right one accepted.")
    print("   The check can fail AND it can pass.")


if __name__ == "__main__":
    print(f"device {DEV} \u00b7 dtype {DT} \u00b7 eps {EPS} \u00b7 tol {TOL}")
    print(f"fp fusion {os.environ.get('TRITON_DEFAULT_FP_FUSION')!r}\n")
    check_derivation(); print()
    check_handwritten(); print()
    check_degenerate(); print()
    check_gradcheck(); print()
    check_rejects(); print()
    check_f345_evidence(); print()
    check_eps_contract(); print()
    ran_kernel = check_kernel()
    n = 8 if ran_kernel else 7
    print(f"\nPASSED {n}/{n} SECTIONS" +
          ("" if ran_kernel else "  (E skipped: no kernel yet)"))
