"""Estimate the Moon's mass from LRO ephemeris data (NASA SPICE).

For a near-circular orbit, gravity supplies the centripetal force:
    G*M*m/r^2 = m*v^2/r   =>   M = r * v^2 / G
LRO's orbit is slightly elliptical, so a single sample is biased by where in the
orbit it was taken; averaging over whole orbits cancels most of that.
"""

import argparse
import os
from pathlib import Path

import numpy as np
import spiceypy as spice

ROOT = Path(__file__).resolve().parent
G = 6.67430e-11  # m^3 kg^-1 s^-2 (CODATA 2018)
MOON_MASS_REF = 7.342e22  # kg, NASA lunar fact sheet; used only for error reporting
START = "2024-06-20T00:00:00"  # inside the SPK coverage (2024-06-16 .. 2024-09-15)


def load_kernels():
    """Load the meta-kernel. Its paths are relative, so resolve them from the repo root."""
    cwd = os.getcwd()
    os.chdir(ROOT)
    try:
        spice.furnsh("kernels/meta_kernel.tm")
    finally:
        os.chdir(cwd)


def lro_states(ets):
    """LRO position (m) and velocity (m/s) relative to the Moon, J2000 frame.

    J2000 is inertial, so no Moon-fixed orientation kernels are needed.
    """
    km = np.array([spice.spkezr("LRO", et, "J2000", "NONE", "MOON")[0] for et in ets])
    return km[:, :3] * 1e3, km[:, 3:] * 1e3


def mass_samples(ets):
    """Circular-orbit mass estimate (kg) at each epoch."""
    pos, vel = lro_states(ets)
    return np.linalg.norm(pos, axis=1) * np.linalg.norm(vel, axis=1) ** 2 / G


def error_pct(mass):
    return (mass - MOON_MASS_REF) / MOON_MASS_REF * 100


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--hours", type=float, default=24, help="averaging window (default 24 h, ~12 orbits)")
    ap.add_argument("--samples", type=int, default=1000)
    ap.add_argument("--plot", metavar="PNG", help="save a figure of the per-sample estimates")
    args = ap.parse_args()

    load_kernels()
    try:
        et0 = spice.utc2et(START)
        ets = et0 + np.linspace(0, args.hours * 3600, args.samples)
        m = mass_samples(ets)
        single, mean = m[0], m.mean()
        print(f"Single sample at {START}: {single:.4e} kg  ({error_pct(single):+.2f}% vs reference)")
        print(f"Mean of {args.samples} samples over {args.hours:g} h: {mean:.4e} kg  ({error_pct(mean):+.2f}% vs reference)")
        print(f"Reference mass: {MOON_MASS_REF:.4e} kg")
        if args.plot:
            import matplotlib

            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot((ets - et0) / 3600, m, lw=1, label="per-sample estimate")
            ax.axhline(mean, color="C1", label=f"{args.hours:g} h mean ({error_pct(mean):+.2f}%)")
            ax.axhline(MOON_MASS_REF, color="k", ls="--", label="reference 7.342e22 kg")
            ax.set(xlabel="hours since " + START, ylabel="estimated Moon mass (kg)")
            ax.legend()
            fig.tight_layout()
            fig.savefig(args.plot, dpi=150)
    finally:
        spice.kclear()


if __name__ == "__main__":
    main()
