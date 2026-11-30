"""Mk5 parameters: identical to Mk4 except the head radius, re-sized for the extra
mass of the printed parts.  Set before balone_v4_params is imported."""
import os

R5 = 451.0            # mm; Mk4 is 390.  Chosen by cad/mk5/check.py --size (net >= +13 g at 0.90 g/L)
os.environ.setdefault("BALONE_R", str(R5))
