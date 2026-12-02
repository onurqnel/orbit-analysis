# Weighing the Moon from a Spacecraft's Orbit

![tests](https://github.com/onurqnel/orbit-analysis/actions/workflows/ci.yml/badge.svg)

Estimates the Moon's mass from real NASA **Lunar Reconnaissance Orbiter (LRO)** trajectory data, using only Newtonian gravity and the spacecraft's measured position and velocity.

**Result:** a 24-hour average gives **7.343 × 10²² kg, within 0.02 % of the accepted 7.342 × 10²² kg**. A naive single-snapshot estimate is off by 1.16 %.

![Per-sample mass estimate over 24 h](docs/estimates.png)

*The single-sample estimate swings ±1.2 % once per ~2 h orbit because LRO's orbit is slightly elliptical. Averaging over whole orbits cancels this.*

## The problem

A planet's mass can't be weighed directly, but a spacecraft orbiting it reveals it. For a near-circular orbit, gravity provides the centripetal force:

```
G·M·m / r² = m·v² / r    →    M = r·v² / G
```

So the mass follows from the orbital radius `r`, orbital speed `v`, and the gravitational constant `G = 6.6743×10⁻¹¹ m³ kg⁻¹ s⁻²`.

## How it works

1. Load NASA NAIF SPICE kernels: an LRO ephemeris (SPK) and leap-second table (LSK), through a meta-kernel.
2. Query LRO's state vector relative to the Moon in the inertial J2000 frame. An inertial frame needs no Moon-orientation kernels.
3. Compute `M = r·v²/G` at 1000 epochs spanning 24 h (about 12 orbits), then average.
4. Compare against the reference mass.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python moon_mass.py                              # prints the estimates
python moon_mass.py --plot docs/estimates.png    # also regenerates the figure
pip install pytest && pytest                     # 3 tests
```

Output:

```
Single sample at 2024-06-20T00:00:00: 7.2565e+22 kg  (-1.16% vs reference)
Mean of 1000 samples over 24 h: 7.3434e+22 kg  (+0.02% vs reference)
Reference mass: 7.3420e+22 kg
```

Options: `--hours` (averaging window) and `--samples`. Works from any working directory.

## Repository layout

| Path | Purpose |
|---|---|
| `moon_mass.py` | The analysis and CLI |
| `tests/` | pytest checks: accuracy bounds and working-directory independence |
| `kernels/` | SPICE data: `meta_kernel.tm`, `lsk/` (leap seconds), `spk/` (LRO trajectory, 2024-06-16 to 2024-09-15) |
| `docs/` | Figure and the original [course report](docs/assignment-report.pdf) |
| `.github/workflows/` | CI running the tests on every push |

## Key technical decisions

- **Average over whole orbits instead of fitting one snapshot.** The first version used one instant and was 1.16 % off. I tried a least-squares fit of the vis-viva equation (`v² = μ(2/r − 1/a)`) and it was no better (0.10 to 0.20 % over 5 to 30 days against 0.02 to 0.04 % for the plain average), so I kept the simpler method.
- **Inertial J2000 frame.** Avoids needing Moon-fixed frame kernels and keeps the data footprint to two small files.
- **Meta-kernel with relative paths, resolved from the repo root in code**, so the script no longer fails when run from another directory.
- **Known limit:** the 0.02 % figure is partly lucky cancellation. The model ignores the Moon's non-uniform gravity field, which the data would need a gravity-harmonics model to correct.

## Skills demonstrated

Scientific Python (NumPy, SpiceyPy), orbital mechanics and coordinate frames, validating numerical results against a reference, reproducible analysis, testing (pytest), CI (GitHub Actions), clear technical writing.

## My role

Sole author: research, implementation, analysis and write-up (originally a university assignment, since extended with orbit averaging, tests, CI and the restructure).

## References

1. NASA. [Lunar Reconnaissance Orbiter](https://science.nasa.gov/mission/lro/)
2. NASA NAIF. [LRO SPICE kernels (PDS data set)](https://naif.jpl.nasa.gov/pub/naif/pds/data/lro-l-spice-6-v1.0/lrosp_1000/aareadme.htm)
3. Annex, A. et al. (2020). SpiceyPy: a Pythonic wrapper for the SPICE toolkit. *JOSS 5*(50), 2050. https://doi.org/10.21105/joss.02050
4. [Planetary mass](https://en.wikipedia.org/wiki/Planetary_mass), Wikipedia.

## License

MIT, see [LICENSE](LICENSE).
