import os

import numpy as np
import spiceypy as spice

import moon_mass as mm


def setup_module():
    mm.load_kernels()


def teardown_module():
    spice.kclear()


def test_single_sample_within_2_percent():
    m = mm.mass_samples([spice.utc2et(mm.START)])[0]
    assert abs(mm.error_pct(m)) < 2


def test_one_day_mean_within_half_percent():
    et0 = spice.utc2et(mm.START)
    m = mm.mass_samples(et0 + np.linspace(0, 86400, 500)).mean()
    assert abs(mm.error_pct(m)) < 0.5


def test_loads_from_any_working_directory(tmp_path):
    spice.kclear()
    cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        mm.load_kernels()
        assert mm.mass_samples([spice.utc2et(mm.START)])[0] > 0
        assert os.getcwd() == str(tmp_path)
    finally:
        os.chdir(cwd)
