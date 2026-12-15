"""Mokymas be vieno jutiklio: tik pagreitis, tik magnetinis laukas (palyginimui: abu = 0,843)."""
from common import *
FEATS["acc3"], FEATS["mag3"] = ACC, MAG
for f in ("acc3", "mag3"):
    run(f"DAE {f}", "x", features=f, noise=0.5, window=9)
