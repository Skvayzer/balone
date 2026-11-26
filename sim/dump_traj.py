"""Run the flight scenario without video and save the trajectory for the Blender path render."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sim import fly
L = fly.run()
out = os.path.join(fly.OUT, f"03_traj{fly.SUF}.npz")
np.savez(out, t=L["t"], x=L["x"], y=L["y"], z=L["z"], yaw=L["yaw"],
         phases=np.array([(a, b, n) for a, b, n, _ in fly.PHASES], dtype=object), com_depth=fly.CFG["com_depth"])
print("wrote", out, len(L["t"]), "samples")
