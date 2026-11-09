#!/usr/bin/env python3
"""Audit a generated kit: manifoldness, size, volume, unsupported overhangs.

    python3 check.py ../print/kit_1-25

Run this after every regeneration. It is deliberately independent of Blender:
if the boolean solver quietly produced rubbish, this is what catches it.
"""
import sys, os, glob
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import meshtools as M

K, RHO, RATE = 0.95, 1.24, 8.0          # fill factor, PLA density, mm^3/s on a P1S
bad = 0
print(f"{'part':22s} {'size (mm)':>24s} {'tris':>6s} {'bnd':>4s} {'nonman':>7s} "
      f"{'flip':>5s} {'cm3':>7s} {'g':>5s} {'h':>5s} {'overhang':>9s}")
for path in sorted(glob.glob(os.path.join(sys.argv[1], "*.stl"))):
    V, F = M.read_stl(path)
    V, F, _ = M.weld(V, F, 1e-5)
    _, counts, flipped = M.edge_stats(F)
    n, area, vol = M.props(V, F)
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    nl = np.divide(n, ln, out=np.zeros_like(n), where=ln > 0)
    lo = V.min(0)
    fz = V[F][:, :, 2]
    loose = (nl[:, 2] < -np.cos(np.deg2rad(45))) & ~(fz.max(axis=1) <= lo[2] + 0.05)
    cm3 = vol.sum() / 1000.0
    b, nm = int((counts == 1).sum()), int((counts > 2).sum())
    bad += (b > 0) + (nm > 0) + (flipped > 0)
    print(f"{os.path.basename(path)[:-4]:22s} {str(np.round(V.max(0)-lo, 2)):>24s} "
          f"{len(F):6d} {b:4d} {nm:7d} {flipped:5d} {cm3:7.1f} {cm3*K*RHO:5.0f} "
          f"{cm3*1000*K/RATE/3600:5.1f} {area[loose].sum():7.0f}mm2")
print("\nALL PARTS MANIFOLD" if not bad else f"\n{bad} PROBLEM(S) - do not print")
