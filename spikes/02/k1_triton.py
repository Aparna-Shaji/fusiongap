
import os
os.environ.setdefault("TRITON_DEFAULT_FP_FUSION", "1")

import torch
import triton
import triton.language as tl


@triton.jit
def _k1_fwd(
    X, R, H, OUT,
    W, EPS, RHO,
    stride_m,
    N,
    BLOCK: tl.constexpr,
):

    # Step 1: Identify the row assigned to this program
    row = tl.program_id(0)

    # Step 2: Generate column offsets
    cols = tl.arange(0, BLOCK)

    # Step 3: Mask padded columns
    mask = cols < N

    # Step 4: Load x and r safely
    x = tl.load(
        X + row * stride_m + cols,
        mask=mask,
        other=0.0
    )

    r = tl.load(
        R + row * stride_m + cols,
        mask=mask,
        other=0.0
    )

    # Step 5: Calculate h and store it
    h = x + r

    tl.store(
        H + row * stride_m + cols,
        h,
        mask=mask
    )

    # Step 6: Calculate mean square across the row
    squared = h * h
    total = tl.sum(squared, axis=0)
    s = total / N

    # Step 7: Load epsilon and calculate reciprocal square root
    eps = tl.load(EPS)
    rho = tl.rsqrt(s + eps)

    # Step 8: Store rho for the backward pass
    tl.store(RHO + row, rho)

    # Step 9: Load the weight vector
    w = tl.load(
        W + cols,
        mask=mask,
        other=0.0
    )

    # Calculate normalized weighted output
    out = (h * rho) * w

    # Store the output
    tl.store(
        OUT + row * stride_m + cols,
        out,
        mask=mask
    )



def k1_fwd_only(x, r, w, eps):
    M, N = x.shape

    if r.shape != x.shape or r.stride(0) != x.stride(0):
        raise ValueError("x and r must have matching shapes and row strides")

    assert x.stride(1) == 1 and r.stride(1) == 1, \
        "kernel indexes columns contiguously"

    if w.shape != (N,) or w.stride(0) != 1:
        raise ValueError("w must be a contiguous vector of length N")

    if eps.ndim != 0:
        raise ValueError("eps must be a scalar tensor")

    h = torch.empty_like(x)
    out = torch.empty_like(x)
    rho = torch.empty(M, dtype=x.dtype, device=x.device)

    BLOCK = max(16, triton.next_power_of_2(N))

    _k1_fwd[(M,)](
        x, r, h, out, w, eps, rho,
        x.stride(0), N,
        BLOCK=BLOCK
    )
    return out, h, rho

@triton.jit
def _k1_bwd(
    H, RHO, W, G_OUT, G_H,
    DH, DW_PART,
    stride_m,
    N,
    BLOCK: tl.constexpr,
):
    row = tl.program_id(0)
    cols = tl.arange(0, BLOCK)
    mask = cols < N
    h = tl.load(H + row * stride_m + cols, mask=mask, other=0.0)
    g_out = tl.load(G_OUT + row * stride_m + cols, mask=mask, other=0.0)
    g_h = tl.load(G_H + row * stride_m + cols, mask=mask, other=0.0)
    w = tl.load(W + cols, mask=mask, other=0.0)

    rho = tl.load(RHO + row)
    yhat = h * rho
    dyhat = g_out * w
    c = tl.sum(dyhat * yhat, axis=0) / N
    dh = rho * (dyhat - yhat * c) + g_h

    tl.store(
        DH + row * stride_m + cols,
        dh,
        mask=mask
    )

    dw_part = g_out * yhat

    tl.store(
        DW_PART + row * stride_m + cols,
        dw_part,
        mask=mask
    )
class _K1TritonFunction(torch.autograd.Function):

    @staticmethod
    def forward(ctx, x, r, w, eps):
        out, h, rho = k1_fwd_only(x, r, w, eps)

        ctx.save_for_backward(h, rho, w)

        return out, h

    @staticmethod
    def backward(ctx, g_out, g_h):
        h, rho, w = ctx.saved_tensors

        g_out = g_out.contiguous()
        g_h = g_h.contiguous()

        M, N = h.shape

        dh = torch.empty_like(h)
        dw_part = torch.empty_like(h)

        BLOCK = max(16, triton.next_power_of_2(N))

        _k1_bwd[(M,)](
            h, rho, w,
            g_out, g_h,
            dh, dw_part,
            h.stride(0), N,
            BLOCK=BLOCK
        )

        dw = dw_part.sum(dim=0)

        return dh, dh, dw, None


def k1_triton(x, r, w, eps):
    return _K1TritonFunction.apply(x, r, w, eps)
