"""Tests for the math.site_velocity-module

Note: pytest can be started with commando:
    python -m pytest -s test_interpolation.py
"""

# Third party imports
import pytest
import numpy as np

# Midgard imports
from midgard.data.position import Position
from midgard.dev import exceptions
from midgard.math.site_velocity import site_velocity
from midgard.math.unit import Unit

#
# Test data
#
GEOTIFF_PATH = "../../notebooks/examples/math/eur_nkg_nkgrf17vel.tif"
PLATE_BOUNDARY_PATH = "../../notebooks/examples/math/PB2002_plates.shp"

@pytest.fixture
def pos():
    """Station position data for testing"""
    return Position([2102928.189605, 721619.617278, 5958196.398820], system="trs")

    
#
# Test 
#
@pytest.mark.parametrize("plate, plate_model, expected_vel", [
                ("eura", "itrf2014", np.array([-0.01708, 0.00968, 0.00792])),  # vx, vy, vz velocity in m/yr for PMM ITRF2014
                ("eura", "itrf2008", np.array([-0.01719, 0.00967, 0.00796])),  # vx, vy, vz velocity in m/yr for PMM ITRF2008 -> #TODO: Check ITRF2008 better.
                ("eura", "nnr_morvel56", np.array([-0.01580, 0.00987, 0.00745])),  # vx, vy, vz velocity in m/yr for PMM NNR-MORVEL56

])
def test_site_velocity(pos, plate, plate_model, expected_vel):
    """Test of site_velocity() function
    
    TODO: Verify, that the expected values are correct. 
    
    https://www.unavco.org/software/geodetic-utilities/plate-motion-calculator/plate-motion-calculator.html
    """
    vel = site_velocity(
            pos = pos,
            plate = plate,
            plate_model = plate_model,
            geotiff_path = GEOTIFF_PATH,
            plate_boundary_path = PLATE_BOUNDARY_PATH,
    )

    print(f"DEBUG test_site_velocity (model={plate_model}): vel({vel[0]:.5f}, {vel[1]:.5f}, {vel[2]:.5f}); "
          f"expected_vel({expected_vel[0]:.5f}, {expected_vel[1]:.5f}, {expected_vel[2]:.5f}))")
        
    # Check velocity solution
    np.testing.assert_allclose(np.array(vel), expected_vel, rtol=0, atol=1e-3)
  
 
