
import torch
import importlib

tests = importlib.import_module("spikes.02.tests_k1")
kernel = importlib.import_module("spikes.02.k1_triton")

inputs = tests.inputs
k1_ref = tests.k1_ref
eps_t = tests.eps_t
k1_fwd_only = kernel.k1_fwd_only

shapes = [
    (4, 8),
    (8, 8),
    (1, 8),
    (8, 1),
    (3, 257),
    (1, 1),
]

print("Forward-only validation")
print("Tolerance: rtol=1e-10, atol=1e-10")
print("=" * 55)

for shape in shapes:
    x, r, w, _, _ = inputs(shape)
    eps = eps_t()

    with torch.no_grad():
        out_ref, h_ref = k1_ref(x, r, w, eps)
        out_got, h_got, rho = k1_fwd_only(x, r, w, eps)

        rho_ref = torch.rsqrt(
            (h_ref * h_ref).mean(dim=-1) + eps
        )

    out_error = (out_ref - out_got).abs().max().item()
    h_error = (h_ref - h_got).abs().max().item()
    rho_error = (rho_ref - rho).abs().max().item()

    print(f"\nShape: {shape}")
    print(f"Output max error: {out_error:.17g}")
    print(f"H max error:      {h_error:.17g}")
    print(f"Rho max error:    {rho_error:.17g}")

    assert torch.isfinite(out_got).all().item(), "Output contains NaN/Inf"
    assert torch.isfinite(h_got).all().item(), "H contains NaN/Inf"
    assert torch.isfinite(rho).all().item(), "Rho contains NaN/Inf"

    torch.testing.assert_close(
        out_got, out_ref, rtol=1e-10, atol=1e-10
    )
    torch.testing.assert_close(
        h_got, h_ref, rtol=1e-10, atol=1e-10
    )
    torch.testing.assert_close(
        rho, rho_ref, rtol=1e-10, atol=1e-10
    )

    print("RESULT: PASS")

print("\nALL SIX FORWARD SHAPES PASSED")
