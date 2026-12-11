
import torch
import importlib

tests = importlib.import_module("spikes.02.tests_k1")
kernel = importlib.import_module("spikes.02.k1_triton")

inputs = tests.inputs
k1_ref = tests.k1_ref
eps_t = tests.eps_t
k1_fwd_only = kernel.k1_fwd_only

# Test only one shape.
x, r, w, _, _ = inputs((4, 8))
eps = eps_t()

with torch.no_grad():
    out_ref, h_ref = k1_ref(x, r, w, eps)
    out_got, h_got, rho = k1_fwd_only(x, r, w, eps)

print("Device:", x.device)
print("Dtype:", x.dtype)
print("Output max absolute error:",
      (out_ref - out_got).abs().max().item())
print("H max absolute error:",
      (h_ref - h_got).abs().max().item())
print("Rho finite:", torch.isfinite(rho).all().item())
print("Output finite:", torch.isfinite(out_got).all().item())
print("H finite:", torch.isfinite(h_got).all().item())
