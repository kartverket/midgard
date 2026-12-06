"""Determine site velocity based on intraplate and plate motion models

Description:
------------

The site velocity determination is based on an intraplate velocity model (e.g. NKG_RF17vel) and an plate motion model (e.g. ITRF2014, NNR-MORVEL52).

The intraplate velocity model is accessed via a GEOTIFF file. The module reads GEOTIFF files (e.g. eur_nkg_nkgrf17vel.tif), which includes 3 bands with rasterdata. Normally with following entries:
    
    band 1: Grid with east velocities in mm/yr
    band 2: Grid with north velocities in mm/yr
    band 3: Grid with up velocities in mm/yr
"""

# Standard library imports
from pathlib import Path
from typing import Tuple

# Third party imports
import numpy as np
import rasterio

# Midgard imports
from midgard.data.position import PositionDelta
from midgard.dev import log
from midgard.math import spatial_interpolation
from midgard.math.plate_motion import PlateMotion
from midgard.math.unit import Unit


def site_velocity(
            pos: "Position",
            plate: str,
            plate_model: str,
            file_path: Path,
) -> "PositionDelta":
    """Determine site velocity 

     The velocity is determined by interpolation in a velocity model grid (given via GEOTIFF file) for the 
     given site coordinate. 

    Args: 
        pos:          Site coordinates given as Position object with unit meter
        plate:        Tectonic plate abbreviation
        plate_model:  Tectonic plate model
        file_path:    File path of GEOTIFF velocity grid file 
          
    Returns:
        Velocities for given site coordinates in meter/year
    """
    
    # Initialize PlateMotion object
    pm = PlateMotion(plate=plate, model=plate_model)
    
    # Read velocity model grid and get intraplate velocities
    with rasterio.open(file_path) as data:
        ve, vn, vu = _interpolate(
                        pos,
                        data,
        )
     
    # Get tectonic plate motion velocity
    v_plate = pm.get_velocity(pos.val, system="trs")
    
    # Conversion from topocentric to geocentric velocities
    dvel_intra = PositionDelta(val=[ve, vn, vu], system="enu", ref_pos=pos)
    
    # Add tectonic plate motion velocity to intraplate velocity
    v_xyz = np.array([dvel_intra.trs.x, dvel_intra.trs.y, dvel_intra.trs.z]) + v_plate
    dvel = PositionDelta(val=v_xyz, system="trs", ref_pos=pos)

    log.debug(f"Site position and velocity: "
              f"\n  xyz: {pos.trs.x:15.6f} {pos.trs.y:15.6f} {pos.trs.z:15.6f}"
              f"\n  vx, vy, vz (intraplate):   {dvel_intra.trs.x:9.6f} {dvel_intra.trs.y:9.6f} {dvel_intra.trs.z:9.6f}"
              f"\n  vx, vy, vz (plate motion): {v_plate[0]:9.6f} {v_plate[1]:9.6f} {v_plate[2]:9.6f}"
              f"\n  vx, vy, vz (total):        {v_xyz[0]:9.6f} {v_xyz[1]:9.6f} {v_xyz[2]:9.6f}")
  
    return dvel


def _get_xy_of_grid(data: rasterio.io.DatasetReader) -> Tuple[np.ndarray, np.ndarray]:
    """Get x and y coordinates of grid points
    
    The rasterio.transform.xy function returns by default the coordinates of the pixel's center. 

    Args:
        data: Rasterio dataset

    Returns:
        Tuple with x and y coordinate grid array with coordinates for each grid point
    """
    cols, rows = np.meshgrid(np.arange(data.width), np.arange(data.height))
    x, y = rasterio.transform.xy(data.transform, rows, cols)

    return np.array(x), np.array(y)


def _interpolate(
        pos: "Position", 
        data: rasterio.io.DatasetReader,
) -> Tuple[float, float, float]:
    """Interpolate in East, North and Up velocities from GEOTIFF bands

    Args:
        pos:        Postion object
        data:       GEOTIFF velocity model grid data

    Returns:
        Velocities for East, North and Up
    """
    lat = np.rad2deg(pos.llh.lat)
    lon = np.rad2deg(pos.llh.lon)
    
    if not (data.bounds.left <= lon <= data.bounds.right):
        log.error(f"Longitude ({lon:.3f}) exceeds GEOTIFF grid longitude boundaries [left: {data.bounds.left:.3f}, "
                  f"right: {data.bounds.right:.3f}]")
        raise ValueError("Grid boundary exceeded.")

    if lat < data.bounds.bottom or lat > data.bounds.top:
        log.error(f"Latitude ({lat:.3f}) exceeds GEOTIFF grid latitude boundaries [bottom: {data.bounds.bottom:.3f}, "
                  f"top: {data.bounds.top:.3f}]")
        raise ValueError("Grid boundary exceeded.")
        
    # Get longitude and latitude coordinates of grid points
    grid_lon, grid_lat = _get_xy_of_grid(data)
    
    # Reshape 1D outputs back into 2D grids matching data.shape
    grid_lon = grid_lon.reshape(data.height, data.width)
    grid_lat = grid_lat.reshape(data.height, data.width)

    # Read all grid bands from GEOTIFF
    bands = data.read([1, 2, 3])
    factors = [Unit(u).to("metres per year").m for u in data.units[:3]]
    grid_ve, grid_vn, grid_vu = (band * factor for band, factor in zip(bands, factors))
        
    # Interpolate in East, North and Up velocity grids for given position
    try:
        ve = spatial_interpolation.interpolate(
                grid_lon, grid_lat, grid_ve, lon, lat, kind = "regular_grid_interpolator"
        )
        vn = spatial_interpolation.interpolate(
                grid_lon, grid_lat, grid_vn, lon, lat, kind = "regular_grid_interpolator"
        )
        vu = spatial_interpolation.interpolate(
                grid_lon, grid_lat, grid_vu, lon, lat, kind = "regular_grid_interpolator"
        )
    except ValueError as err:
        log.error(f"Grid boundaries are exceeded. Error: {err}") 
        raise ValueError("Grid boundary exceeded.") from err

    return ve.item(), vn.item(), vu.item()
