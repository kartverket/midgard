"""Tests for the math.site_velocity-module

Note: pytest can be started with commando:
    python -m pytest -s test_site_velocity.py
"""

# Standard libary imports
import csv
from pathlib import Path

# Third party imports
import pandas as pd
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
def pos_zimm():
    """Station position data for testing (IGS station Zimmerwald)
    """
    return Position([4331296.8586, 567556.1482, 4633134.1088], system="trs")
    
def read_posvel_csv():
    """Read position values and expected velocity from file"""
    file_path = Path(__file__).parent / "files" / "posvel_itrf2020_epoke_2020.csv"
    with open(file_path, mode="r", newline="", encoding="utf-8") as fid:
    
        # Filter out comment lines (and optional empty lines) before DictReader reads the header
        filtered_lines = (
            line for line in fid 
            if line.strip() and not line.lstrip().startswith("#")
        )
        return list(csv.DictReader(filtered_lines))

   
#
# Test 
#
#@pytest.mark.skip(reason="ITRF2020 site velocities does not correspond very well to NNR-MORVEL56 model") 
@pytest.mark.parametrize("df_posvel",  read_posvel_csv())
def test_site_velocity(df_posvel):
    """Test of site_velocity() function, whereby the plate is self-chosen and NNR-MORVEL56 is used as default
    """ 
    pos =  Position([ float(df_posvel["x"]), float(df_posvel["y"]), float(df_posvel["z"]) ], system="trs")
    expected_vel = np.array([ float(df_posvel["vx"]), float(df_posvel["vy"]), float(df_posvel["vz"]) ])
    
    vel = site_velocity(
            pos = pos,
            geotiff_path = GEOTIFF_PATH,
            plate_boundary_path = PLATE_BOUNDARY_PATH,
    )

    print(f"DEBUG test_site_velocity {df_posvel['stat']}: vel({vel[0]:.5f}, {vel[1]:.5f}, {vel[2]:.5f}); "
          f"expected_vel({expected_vel[0]:.5f}, {expected_vel[1]:.5f}, {expected_vel[2]:.5f}))")
        
    # Check velocity solution
    np.testing.assert_allclose(np.array(vel), expected_vel, rtol=0, atol=1e-2)
  
  
@pytest.mark.parametrize("plate, plate_model, expected_vel", [
                ("eura", "itrf2020", np.array([-0.01373, 0.01772, 0.01066])),  # vx, vy, vz velocity in m/yr for PMM ITRF2020
                ("eura", "itrf2014", np.array([-0.01406, 0.01808, 0.01093])),  # vx, vy, vz velocity in m/yr for PMM ITRF2014
                ("eura", "itrf2008", np.array([-0.01406, 0.01761, 0.01098])),  # vx, vy, vz velocity in m/yr for PMM ITRF2008 
                ("eura", "nnr_morvel56", np.array([-0.01304, 0.01606, 0.01022])),  # vx, vy, vz velocity in m/yr for PMM NNR-MORVEL56

])
def test_site_velocity_plate_models(pos_zimm, plate, plate_model, expected_vel):
    """Test of site_velocity() function for different plate models
    
    The expected values are collected from UNAVO website for IGS station ZIMM.
    
        https://www.unavco.org/software/geodetic-utilities/plate-motion-calculator/plate-motion-calculator.html
    """   
    vel = site_velocity(
            pos = pos_zimm,
            plate = plate,
            plate_model = plate_model,
            geotiff_path = GEOTIFF_PATH,
            plate_boundary_path = PLATE_BOUNDARY_PATH,
    )

    print(f"DEBUG test_site_velocity_plate_models (model={plate_model}): vel({vel[0]:.5f}, {vel[1]:.5f}, {vel[2]:.5f}); "
          f"expected_vel({expected_vel[0]:.5f}, {expected_vel[1]:.5f}, {expected_vel[2]:.5f}))")
        
    # Check velocity solution
    np.testing.assert_allclose(np.array(vel), expected_vel, rtol=0, atol=1e-3)
    
    

 
