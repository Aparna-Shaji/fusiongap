"""SPIKE-02 probe. Can this stack do float64 inside a Triton kernel?
Not spike time. Writes nothing, imports nothing from src/."""
import os
# R22 and setup.sh lines 30-39: setup.sh pins this UNSET on purpose and every
# spike sets it per run, so a run's arithmetic never depends on whose shell
# launched it. spikes/4J line 42 is the precedent. F338: this file shipped
# without it at 3a2b486 and ran under Triton 3.9's backward-compatibility
# default. F339: that default becomes DISABLED in Triton 3.10, silently.
os.environ.setdefault("TRITON_DEFAULT_FP_FUSION", "1")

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

torch.manual_seed(0)   # F343: unseeded runs are not comparable to each other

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
