"""Tests for regular-grid latitude handling (issue #143).

pyspharm/SPHEREPACK 'regular' grids include both poles for even and odd
numbers of latitudes (spacing 180/(nlat-1)). Equally-spaced pole-less
grids (e.g. 89.5 ... -89.5) must not be passed to pyspharm as 'regular',
and planetary vorticity on a regular grid must be evaluated at the
pole-including latitudes.
"""
from __future__ import absolute_import

import numpy as np
import pytest

from windspharm._common import inspect_gridtype
from windspharm.standard import VectorWind


@pytest.mark.parametrize('nlat', [72, 73, 180, 181])
def test_regular_grid_including_poles(nlat):
    lats = np.linspace(90, -90, nlat)
    assert inspect_gridtype(lats) == 'regular'


@pytest.mark.parametrize('nlat', [72, 180])
def test_poleless_regular_grid_rejected(nlat):
    delta = 180. / nlat
    lats = np.linspace(90 - 0.5 * delta, -90 + 0.5 * delta, nlat)
    with pytest.raises(ValueError, match='poles'):
        inspect_gridtype(lats)


@pytest.mark.parametrize('nlat', [72, 73])
def test_planetaryvorticity_regular_grid_latitudes(nlat):
    nlon = 144
    u = np.zeros((nlat, nlon))
    v = np.zeros((nlat, nlon))
    w = VectorWind(u, v, gridtype='regular')
    f = w.planetaryvorticity()
    lats = np.linspace(90, -90, nlat)
    expected = 2. * 7.292e-05 * np.sin(np.deg2rad(lats))
    np.testing.assert_allclose(f[:, 0], expected, rtol=1e-6)
    # The pole rows are included for even nlat as well.
    assert f[0, 0] == pytest.approx(2. * 7.292e-05, rel=1e-6)
    assert f[-1, 0] == pytest.approx(-2. * 7.292e-05, rel=1e-6)
