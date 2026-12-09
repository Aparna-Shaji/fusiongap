"""SPIKE-02 probe. Can this stack do float64 inside a Triton kernel?
Not spike time. Writes nothing, imports nothing from src/."""
import torch, triton
import triton.language as tl

N, BLOCK, EPS = 256, 256, 1e-12

@triton.jit
def _probe(H, OUT, N: tl.constexpr, BLOCK: tl.constexpr, eps):
    cols = tl.arange(0, BLOCK)
    mask = cols < N
    h = tl.load(H + cols, mask=mask, other=0.0)
    s = tl.sum(h * h, axis=0) / N
    rho = 1.0 / tl.sqrt(s + eps)
    tl.store(OUT + cols, h * rho, mask=mask)

print("torch   :", torch.__version__)
print("triton  :", triton.__version__)
print("device  :", torch.cuda.get_device_name(0),
      "cc", torch.cuda.get_device_capability(0))
for name in ("rsqrt", "sqrt", "sum"):
    print(f"tl.{name:9s} present:", hasattr(tl, name))
print("tl.math.rsqrt present:",
      hasattr(getattr(tl, "math", None), "rsqrt") if hasattr(tl, "math") else False)

h = torch.randn(N, dtype=torch.float64, device="cuda")
out = torch.empty_like(h)
_probe[(1,)](h, out, N=N, BLOCK=BLOCK, eps=EPS)
torch.cuda.synchronize()

ref = h / torch.sqrt((h * h).mean() + EPS)
err = (out - ref).abs().max().item()
scale = ref.abs().max().item()
rel = err / scale

print("kernel out dtype :", out.dtype)
print("max abs error    :", f"{err:.3e}")
print("max rel error    :", f"{rel:.3e}")
# This check can fail AND can pass: fp32 arithmetic anywhere in the chain
# lands around 1e-7 relative; genuine fp64 lands near 1e-16.
print("VERDICT:", "FP64-OK" if rel < 1e-14 else f"NOT-FP64 (rel {rel:.3e})")
