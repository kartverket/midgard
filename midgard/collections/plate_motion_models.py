"""Dataclass for handling tectonic plate motion models

Description:
------------

You can add your own tectonic plate motion models via adding at the end of file:
    
    <model name> = PlateMotionModel(
                    name: <model name>
                    description: <model description>
                    pole: <List with rotation pole definitions for different tectonics plate>
    )


Example:
--------

import numpy as np
from midgard.collections import plate_motion_models

# Get list with available plate models
models = plate_motion_models.models()

# Get PlateMotionModel instance for a given tectonic name
model = plate_motion_models.get("itrf2014")

# Get RotationPole object for Eurasian tectonic plate
pole = model.get_pole("eura", unit="radian per year")

# Determine station velocity for given station position
pos = np.array([2102928.189605, 721619.617278, 5958196.398820])
pole_vec = [pole.wx, pole.wy, pole.wz]
vel = np.cross(pole_vec, pos)
"""


# Standard library imports
from dataclasses import dataclass, replace  # pip install dataclasses on Python 3.6
from typing import Dict, List, Union

# Midgard imports
from midgard.dev import exceptions
from midgard.math.unit import Unit


_PLATE_MOTION_MODELS: Dict[str, "PlateMotionModel"] = dict()


def get(model: str) -> "PlateMotionModel":
    """Get a tectonic plate motion model by name
    
    Args:
        model: Plate motion model name
        
    Returns:
        Instance of PlateMotionModel dataclass
    """
    try:
        return replace(_PLATE_MOTION_MODELS[model])   # Make a copy of PlateMotionModel object
    except KeyError:
        models = ", ".join(sorted(_PLATE_MOTION_MODELS))
        raise exceptions.UnknownSystemError(f"Tectonic plate model {model!r} unknown. Use one of {models}")
        
        
def models() -> List[str]:
    """Get a list of available tectonic plate motion models
        
    Returns:
        List of available tectonic plate motion models
    
    """
    return list(_PLATE_MOTION_MODELS.keys())


@dataclass(eq=True, frozen=True)
class PlateMotionModel:
    """Dataclass for plate motion model
    
    Attributes:
        name:        Name of plate motion model
        description: Description of plate motion model
        poles:       Dictionary with rotation pole definition for defined tectonic plates
    """
    __slots__ = ["name", "description", "poles"]
    
    name: str
    description: str
    poles: Dict[str, object]

    def __post_init__(self) -> None:
        """Simple registration of Plate models"""
        _PLATE_MOTION_MODELS[self.name] = self
        
    @property
    def plates(self) -> List[str]:
        """Get a list of available tectonic plates of plate motion model
            
        Returns:
            List of available tectonic plates of plate motion model
        
        """
        return list(self.poles.keys())
    
    
    def to_unit(self, unit: str) -> None:
        """Change rotation pole unit for all tectonic plates
        
        Args:
            unit:  Define unit of rotation pole (e.g. 'radian per year', 'milliarcsecond per year')
        """
        for plate, pole in self.poles.items():
            for entry in ["wx", "wy", "wz", "dwx", "dwy", "dwz"]:
                setattr(pole, entry, getattr(pole, entry) * Unit(pole.unit).to(unit).m)
            pole.unit = unit
            self.poles[plate] = replace(pole) # Make a copy of RotationPole object
    
    
    def get_pole(self, plate: str, unit: Union[None, str] = None ) -> "RotationPole":
        """Get rotation pole object for given tectonic plate
        
        Args:
            plate: Name of tectonic plate (e.g. eura)
            model: Plate motion model name
            unit:  Define unit of rotation pole (e.g. 'radian per year', 'milliarcsecond per year')
            
        Returns:
            Instance of RotationPole dataclass for chosen tectonic plate
        """
        try:
            pole = replace(self.poles[plate])  # Make a copy of RotationPole object
        except KeyError:
            plates = ", ".join(sorted(self.poles.keys()))
            raise exceptions.UnknownSystemError(f"Tectonic plate {plate!r} unknown in plate motion model {self.name}. Use one of {plates}")

        if unit:
            for entry in ["wx", "wy", "wz", "dwx", "dwy", "dwz"]:
                setattr(pole, entry, getattr(pole, entry) * Unit(pole.unit).to(unit).m)
            pole.unit = unit
            
        return pole


@dataclass(eq=True, frozen=False)
class RotationPole:
    """Dataclass for plate motion model
    
    Attributes:
        name:           Name of tectonic plate
        wx, wy, wx:     Rotation pole (angular velocity) components 
        dwx, dwy, dwz:  Standard deviation of rotation pole components 
        unit:           Unit of rotation pole entries
        description:    Description of tectonic plate
    """
    __slots__ = ["name", "wx", "wy", "wz", "dwx", "dwy", "dwz", "unit", "description"]
    
    name: str
    wx: float
    wy: float
    wz: float
    dwx: float
    dwy: float
    dwz: float
    unit: str
    description: str


#
# ITRF2020 plate motion model
#
# Reference: Altamimi, Z., Metivier, L., Rebischung, P., Collilieux, X., Charnard, K. and Barneoud, J. (2023): "ITRF2020 plate motion 
#            model", Geophysical Research Letters, doi: 10.1029/2023GL106373
#
itrf2020 = PlateMotionModel(
    name="itrf2020", 
    description="ITRF2020 plate motion model",
    poles= dict(
        amur=RotationPole("amur", wx=-0.131, wy=-0.551, wz= 0.837, dwx=0.009, dwy=0.014, dwz=0.015, unit="milliarcsecond per year", description="Amurian plate"),
        anta=RotationPole("anta", wx=-0.269, wy=-0.312, wz= 0.678, dwx=0.003, dwy=0.003, dwz=0.004, unit="milliarcsecond per year", description="Antarctic plate"),
        arab=RotationPole("arab", wx= 1.129, wy=-0.146, wz= 1.438, dwx=0.025, dwy=0.027, dwz=0.016, unit="milliarcsecond per year", description="Arabian plate"),
        aust=RotationPole("aust", wx= 1.487, wy= 1.175, wz= 1.223, dwx=0.003, dwy=0.003, dwz=0.003, unit="milliarcsecond per year", description="Australian plate"),
        carb=RotationPole("carb", wx= 0.207, wy=-1.422, wz= 0.726, dwx=0.076, dwy=0.174, dwz=0.061, unit="milliarcsecond per year", description="Caribbean plate"),
        eura=RotationPole("eura", wx=-0.085, wy=-0.519, wz= 0.753, dwx=0.003, dwy=0.003, dwz=0.003, unit="milliarcsecond per year", description="Eurasian plate"),
        indi=RotationPole("indi", wx= 1.137, wy= 0.013, wz= 1.444, dwx=0.008, dwy=0.040, dwz=0.016, unit="milliarcsecond per year", description="Indian plate"),
        nazc=RotationPole("nazc", wx=-0.327, wy=-1.561, wz= 1.605, dwx=0.006, dwy=0.018, dwz=0.008, unit="milliarcsecond per year", description="Nazca plate"),
        noam=RotationPole("noam", wx= 0.045, wy=-0.666, wz=-0.098, dwx=0.003, dwy=0.003, dwz=0.003, unit="milliarcsecond per year", description="North American plate"),
        nubi=RotationPole("nubi", wx= 0.090, wy=-0.585, wz= 0.717, dwx=0.003, dwy=0.003, dwz=0.004, unit="milliarcsecond per year", description="Nubia plate"),
        pcfc=RotationPole("pcfc", wx=-0.404, wy= 1.021, wz=-2.154, dwx=0.003, dwy=0.003, dwz=0.004, unit="milliarcsecond per year", description="Pacific plate"),
        soam=RotationPole("soam", wx=-0.261, wy=-0.282, wz=-0.157, dwx=0.004, dwy=0.004, dwz=0.003, unit="milliarcsecond per year", description="South American plate"),
        soma=RotationPole("soma", wx=-0.081, wy=-0.719, wz= 0.864, dwx=0.014, dwy=0.015, dwz=0.005, unit="milliarcsecond per year", description="Somali plate"),
    )
)


#
# ITRF2014 plate motion model
#
# Reference: Altamimi, Z., Metivier, L., Rebischung, P., Rouby, H. and Collilieux, X. (2017): "ITRF2014 plate motion 
#            model", Geophysical Journal International, doi: 10.1093/gji/ggx136
#
itrf2014 = PlateMotionModel(
    name="itrf2014", 
    description="ITRF2014 plate motion model",
    poles= dict(
        anta=RotationPole("anta", wx=-0.248, wy=-0.324, wz= 0.675, dwx=0.004, dwy=0.004, dwz=0.008, unit="milliarcsecond per year", description="Antarctic plate"),
        arab=RotationPole("arab", wx= 1.154, wy=-0.136, wz= 1.444, dwx=0.020, dwy=0.022, dwz=0.014, unit="milliarcsecond per year", description="Arabian plate"),
        aust=RotationPole("aust", wx= 1.510, wy= 1.182, wz= 1.215, dwx=0.004, dwy=0.004, dwz=0.004, unit="milliarcsecond per year", description="Australian plate"),
        eura=RotationPole("eura", wx=-0.085, wy=-0.531, wz= 0.770, dwx=0.004, dwy=0.002, dwz=0.005, unit="milliarcsecond per year", description="Eurasian plate"),
        indi=RotationPole("indi", wx= 1.154, wy=-0.005, wz= 1.454, dwx=0.027, dwy=0.117, dwz=0.035, unit="milliarcsecond per year", description="Indian plate"),
        nazc=RotationPole("nazc", wx=-0.333, wy=-1.544, wz= 1.623, dwx=0.006, dwy=0.015, dwz=0.007, unit="milliarcsecond per year", description="Nazca plate"),
        noam=RotationPole("noam", wx= 0.024, wy=-0.694, wz=-0.063, dwx=0.002, dwy=0.005, dwz=0.004, unit="milliarcsecond per year", description="North American plate"),
        nubi=RotationPole("nubi", wx= 0.099, wy=-0.614, wz= 0.733, dwx=0.004, dwy=0.003, dwz=0.003, unit="milliarcsecond per year", description="Nubia plate"),
        pcfc=RotationPole("pcfc", wx=-0.409, wy= 1.047, wz=-2.169, dwx=0.003, dwy=0.004, dwz=0.004, unit="milliarcsecond per year", description="Pacific plate"),
        soam=RotationPole("soam", wx=-0.270, wy=-0.301, wz=-0.140, dwx=0.006, dwy=0.006, dwz=0.003, unit="milliarcsecond per year", description="South American plate"),
        soma=RotationPole("soma", wx=-0.121, wy=-0.794, wz= 0.884, dwx=0.035, dwy=0.034, dwz=0.008, unit="milliarcsecond per year", description="Somali plate"),
    )
)


#
# ITRF2008 plate motion model
#
# Reference: Altamimi, Z., Metivier, L., and Collilieux, X. (2012): "ITRF2008 plate motion model", Journal of 
#            Geophysical Research, doi: 10.1029/2011JB008930
#
itrf2008 = PlateMotionModel(
    name="itrf2008", 
    description="ITRF2008 plate motion model",
    poles= dict(
        amur=RotationPole("amur", wx=-0.190, wy=-0.442, wz= 0.915, dwx=0.040, dwy=0.051, dwz=0.049, unit="milliarcsecond per year", description="Amurian plate"),
        anta=RotationPole("anta", wx=-0.252, wy=-0.302, wz= 0.643, dwx=0.008, dwy=0.006, dwz=0.009, unit="milliarcsecond per year", description="Antarctic plate"),
        arab=RotationPole("arab", wx= 1.202, wy=-0.054, wz= 1.485, dwx=0.082, dwy=0.100, dwz=0.063, unit="milliarcsecond per year", description="Arabian plate"),
        aust=RotationPole("aust", wx= 1.504, wy= 1.172, wz= 1.228, dwx=0.007, dwy=0.007, dwz=0.007, unit="milliarcsecond per year", description="Australian plate"),
        carb=RotationPole("carb", wx= 0.049, wy=-1.088, wz= 0.664, dwx=0.201, dwy=0.417, dwz=0.146, unit="milliarcsecond per year", description="Caribbean plate"),
        eura=RotationPole("eura", wx=-0.083, wy=-0.534, wz= 0.750, dwx=0.008, dwy=0.007, dwz=0.008, unit="milliarcsecond per year", description="Eurasian plate"),
        indi=RotationPole("indi", wx= 1.232, wy= 0.303, wz= 1.540, dwx=0.031, dwy=0.128, dwz=0.030, unit="milliarcsecond per year", description="Indian plate"),
        nazc=RotationPole("nazc", wx=-0.330, wy=-1.551, wz= 1.625, dwx=0.011, dwy=0.029, dwz=0.013, unit="milliarcsecond per year", description="Nazca plate"),
        noam=RotationPole("noam", wx= 0.035, wy=-0.662, wz=-0.100, dwx=0.008, dwy=0.009, dwz=0.008, unit="milliarcsecond per year", description="North American plate"),
        nubi=RotationPole("nubi", wx= 0.095, wy=-0.598, wz= 0.723, dwx=0.009, dwy=0.007, dwz=0.009, unit="milliarcsecond per year", description="Nubia plate"),
        pcfc=RotationPole("pcfc", wx=-0.411, wy= 1.036, wz=-2.166, dwx=0.007, dwy=0.007, dwz=0.009, unit="milliarcsecond per year", description="Pacific plate"),
        soam=RotationPole("soam", wx=-0.243, wy=-0.311, wz=-0.154, dwx=0.009, dwy=0.010, dwz=0.009, unit="milliarcsecond per year", description="South American plate"),
        soma=RotationPole("soma", wx=-0.080, wy=-0.745, wz= 0.897, dwx=0.028, dwy=0.030, dwz=0.012, unit="milliarcsecond per year", description="Somali plate"),
        sund=RotationPole("sund", wx= 0.047, wy=-1.000, wz= 0.975, dwx=0.381, dwy=1.570, dwz=0.045, unit="milliarcsecond per year", description="Sundaland plate"),
    )
)


#
# NNR-MORVEL56 plate motion model
#
# Webside: http://www.geology.wisc.edu/~chuck/MORVEL/MRVL_AVs.html
#
# Reference: Argus, D.F., R.G. Gordon, and C.DeMets, Geologically current motion of 56 plates relative to the 
#            no-net-rotation reference frame, Geochemistry, Geophysics, Geosystems, 12, No. 11, 13 pp.,
#            https://doi.org/10.1029/2011GC003751, 2011. 
#
#
#    Plate          Abbr  Lat    Lon      w              RMS   Area
#                         deg N  deg E    deg/Myr        mm/yr
#    ________________________________________________________________
#    MORVEL Plates
#    Amur            am   63.17  −122.82  0.297 ± 0.020  28.1  0.1307
#    Antarctica      an   65.42  −118.11  0.250 ± 0.008  15.2  1.4327
#    Arabia          ar   48.88    −8.49  0.559 ± 0.016  47.6  0.1208
#    Australia       au   33.86    37.94  0.632 ± 0.017  63.1  0.9214
#    Capricorn       cp   44.44    23.09  0.608 ± 0.019  66.2  0.2036
#    Caribbean       ca   35.20   −92.62  0.286 ± 0.023  14.9  0.0730
#    Cocos           co   26.93  −124.31  1.198 ± 0.045  74.6  0.0722
#    Eurasia         eu   48.85  −106.50  0.223 ± 0.009  22.8  1.1963
#    India           in   50.37    −3.29  0.544 ± 0.010  57.6  0.3064
#    Juan de Fuca    jf  −38.31    60.04  0.951 ± 0.256  17.4  0.0063
#    Lwandle         lw   51.89   −69.52  0.286 ± 0.026  26.5  0.1171
#    Macquarie       mq   49.19    11.05  1.144 ± 0.274  49.5  0.0079
#    Nazca           nz   46.23  −101.06  0.696 ± 0.029  70.0  0.3967
#    North America   na   −4.85   −80.64  0.209 ± 0.013  19.8  1.3657
#    Nubia           nb   47.68   −68.44  0.292 ± 0.007  29.2  1.4406
#    Pacific         pa  −63.58   114.70  0.651 ± 0.011  65.5  2.5768
#    Philippine Sea  ps  −46.02   −31.36  0.910 ± 0.050  52.6  0.1341
#    Rivera          ri   20.25  −107.29  4.536 ± 0.630  11.8  0.0025
#    Sandwich        sw  −29.94   −36.87  1.362 ± 0.744  72.6  0.0045
#    Scotia          sc   22.52  −106.15  0.146 ± 0.016  16.2  0.0419
#    Somalia         sm   49.95   −84.52  0.339 ± 0.011  31.0  0.3548
#    South America   sa  −22.62  −112.83  0.109 ± 0.011  10.6  1.0034
#    Sunda           su   50.06   −95.02  0.337 ± 0.020  32.2  0.2197
#    Sur             sr  −32.50  −111.32  0.107 ± 0.028  11.0  0.0271
#    Yangtze         yz   63.03  −116.62  0.334 ± 0.013  36.5  0.0542
#    Bird's [2003] Plates
#    Aegean Sea      AS   19.43   122.87  0.124 ± 0.050  13.7  0.0079
#    Altiplano       AP   −6.58   −83.98  0.488 ± 0.053  16.9  0.0205
#    Anatolia        AT   40.11    26.66  1.210 ± 0.049  14.0  0.0142
#    Balmoral Reef   BR  −63.74   142.06  0.490 ± 0.045  44.1  0.0048
#    Banda Sea       BS   −1.49   121.64  2.475 ± 0.058  33.1  0.0171
#    Birds Head      BH  −40.00   100.50  0.799 ± 0.089  66.2  0.0129
#    Burma           BU   −6.13   −78.10  2.229 ± 0.060  40.3  0.0127
#    Caroline        CL  −72.78    72.05  0.607 ± 0.047  67.3  0.0376
#    Conway Reef     CR  −20.40   170.53  3.923 ± 0.048  33.9  0.0036
#    Easter          EA   24.97    67.53 11.334 ± 0.081  44.9  0.0041
#    Futuna          FT  −16.33   178.07  5.101 ± 0.047  41.9  0.0008
#    Galapagos       GP    2.53    81.18  5.487 ± 0.063  55.9  0.0004
#    Juan Fernandez  JZ   34.25    70.74 22.368 ± 0.087  86.8  0.0024
#    Kermadec        KE   39.99     6.46  2.347 ± 0.048  45.4  0.0124
#    Manus           MN   −3.67   150.27 51.569 ± 0.061  55.8  0.0002
#    Maoke           MO   14.25    92.67  0.774 ± 0.049  64.4  0.0028
#    Mariana         MA   11.05   137.84  1.306 ± 0.070  26.7  0.0104
#    Molucca Sea     MS    2.15   −56.09  3.566 ± 0.058  20.9  0.0103
#    New Hebrides    NH    0.57    −6.60  2.469 ± 0.045  84.0  0.0159
#    Niuafo’ou       NI   −3.29  −174.49  3.314 ± 0.067  86.2  0.0031
#    North Andes     ND   17.73  −122.68  0.116 ± 0.051   9.6  0.0239
#    North Bismarck  NB  −45.04   127.64  0.856 ± 0.045  69.0  0.0096
#    Okhotsk         OK   30.30   −92.28  0.229 ± 0.051  25.0  0.0748
#    Okinawa         ON   36.12   137.92  2.539 ± 0.050  61.8  0.0080
#    Panama          PM   31.35  −113.90  0.317 ± 0.055  21.6  0.0067
#    Shetland        SL   50.71  −143.47  0.268 ± 0.048  22.5  0.0018
#    Solomon Sea     SS   −2.87   130.62  1.703 ± 0.049  71.9  0.0032
#    South Bismarck  SB    6.88   −31.89  8.111 ± 0.091  48.3  0.0076
#    Timor           TI   −4.44   113.50  1.864 ± 0.067  47.8  0.0087
#    Tonga           TO   25.87     4.48  8.942 ± 0.100 121.8  0.0062
#    Woodlark        WL    0.10   128.52  1.744 ± 0.049  66.6  0.0112
# 
# Note: Conversion from rotation vector (Euler pole) from spherical to cartesian representation is calculated based on:
#
#           :math:`\\omega_x = \\omega * \\cos(lat) * \\cos(lon)`    # X-coordinate of Euler pole
#           :math:`\\omega_y = \\omega * \\cos(lat) * \\sin(lon)`    # Y-coordinate of Euler pole
#           :math:`\\omega_z = \\omega * \\sin(lat)`                 # Z-coordinate of Euler pole
#           
#       with            
#           :math:`lat`    - latitude of Euler Pole in degree
#           :math:`lon`    - longitude of Euler Pole in degree
#           :math:`omega`  - magnitude of rotation of Euler Pole in degree per million years
#
#       The Midgard module midgard.math.plate_motion can be used to convert Euler pole from spherical to cartesian
#       representation like:
#
#           from midgard.math.plate_motion import PlateMotion
#           pm = PlateMotion(plate="amur")
#           pm.to_cartesian([63.17, -122.82, 0.297])  # Euler pole in spherical coordinates for Amur tectonic plate
#
#           Output:
#               array([-0.26155799, -0.40554759,  0.95410021])  # Euler pole in cartesian coordinates for Amur 
#                                                               # tectonic plate
#
nnr_morvel56 = PlateMotionModel(
    name="nnr_morvel56", 
    description="NNR-MORVEL56 plate motion model",
    poles= dict(
        # MORVEL PLATES
        amur=RotationPole("amur", wx=  -0.26156, wy=  -0.40555, wz=   0.95410, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Amurian plate"),
        anta=RotationPole("anta", wx=  -0.17639, wy=  -0.33021, wz=   0.81844, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Antarctic plate"),
        arab=RotationPole("arab", wx=   1.30893, wy=  -0.19539, wz=   1.51601, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Arabian plate"),
        aust=RotationPole("aust", wx=   1.49003, wy=   1.16163, wz=   1.26766, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Australian plate"),
        capr=RotationPole("capr", wx=   1.43757, wy=   0.61288, wz=   1.53251, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Capricorn plate"),
        carb=RotationPole("carb", wx=  -0.03846, wy=  -0.84045, wz=   0.59349, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Caribbean plate"),
        coco=RotationPole("coco", wx=  -2.16738, wy=  -3.17607, wz=   1.95327, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Cocos plate"),
        eura=RotationPole("eura", wx=  -0.15004, wy=  -0.50651, wz=   0.60450, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Eurasian plate"),
        indi=RotationPole("indi", wx=   1.24706, wy=  -0.07169, wz=   1.50832, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Indian plate"),
        juan=RotationPole("juan", wx=   1.34157, wy=   2.32742, wz=  -2.12234, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Juan de Fuca plate"),
        lwan=RotationPole("lwan", wx=   0.22233, wy=  -0.59528, wz=   0.81012, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Lwandle plate"),
        macq=RotationPole("macq", wx=   2.64169, wy=   0.51589, wz=   3.11714, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Macquarie plate"),
        nazc=RotationPole("nazc", wx=  -0.33251, wy=  -1.70109, wz=   1.80935, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Nazca plate"),
        noam=RotationPole("noam", wx=   0.12193, wy=  -0.73972, wz=  -0.06361, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="North American plate"),
        nubi=RotationPole("nubi", wx=   0.26008, wy=  -0.65822, wz=   0.77725, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Nubia plate"),
        pcfc=RotationPole("pcfc", wx=  -0.43574, wy=   0.94737, wz=  -2.09883, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Pacific plate"),
        phil=RotationPole("phil", wx=   1.94255, wy=  -1.18388, wz=  -2.35735, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Philippine Sea plate"),
        rive=RotationPole("rive", wx=  -4.55332, wy=  -14.62801,wz=   5.65195, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Rivera plate"),
        sand=RotationPole("sand", wx=   3.39908, wy=  -2.54932, wz=  -2.44715, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Sandwich plate"),
        scot=RotationPole("scot", wx=  -0.13505, wy=  -0.46636, wz=   0.20131, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Scotia plate"),
        soam=RotationPole("soam", wx=   0.07499, wy=  -0.78168, wz=   0.93420, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="South American plate"),
        soma=RotationPole("soma", wx=  -0.14054, wy=  -0.33384, wz=  -0.15092, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Somali plate"),
        sund=RotationPole("sund", wx=  -0.06815, wy=  -0.77587, wz=   0.93018, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Sunda plate"),
        sur_=RotationPole("sur_", wx=  -0.11812, wy=  -0.30264, wz=  -0.20697, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Sur plate"),
        yang=RotationPole("ynag", wx=  -0.24434, wy=  -0.48751, wz=   1.07163, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Yangtze plate"),
        # BIRD's [2003] PLATES
        aegs=RotationPole("aegs", wx=  -0.22848, wy=   0.35358, wz=   0.14850, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Aegean Sea"),
        altp=RotationPole("altp", wx=   0.18303, wy=  -1.73560, wz=  -0.20131, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Altiplano"),
        antl=RotationPole("antl", wx=   2.97732, wy=   1.49483, wz=   2.80638, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Anatolia"),
        blrf=RotationPole("blrf", wx=  -0.61552, wy=   0.47986, wz=  -1.58195, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Balmoral Reef"),
        bans=RotationPole("bans", wx=  -4.67243, wy=   7.58306, wz=  -0.23168, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Banda Sea"),
        birh=RotationPole("birh", wx=  -0.40155, wy=   2.16655, wz=  -1.84891, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Birds Head"),
        burm=RotationPole("burm", wx=   1.64520, wy=  -7.80705, wz=  -0.85688, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Burma"),
        carl=RotationPole("carl", wx=   0.19937, wy=   0.61542, wz=  -2.08725, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Caroline"),
        conr=RotationPole("conr", wx= -13.05665, wy=   2.17791, wz=  -4.92281, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Conway Reef"),
        easr=RotationPole("easr", wx=  14.13701, wy=  34.18038, wz=  17.22447, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Easter"),
        futu=RotationPole("futu", wx= -17.61278, wy=   0.59351, wz=  -5.16328, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Futuna"),
        galp=RotationPole("galp", wx=   3.02582, wy=  19.50059, wz=   0.87196, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Galapagos"),
        jufe=RotationPole("jufe", wx=  21.95550, wy=  62.83565, wz=  45.31975, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Juan Fernandez"),
        kerm=RotationPole("kerm", wx=   6.43231, wy=   0.72832, wz=   5.42991, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Kermadec"),
        manu=RotationPole("manu", wx=-160.88127, wy=  91.87673, wz= -11.88332, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Manus"),
        maok=RotationPole("maok", wx=  -0.12581, wy=   2.69773, wz=   0.68588, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Maoke"),
        mari=RotationPole("mari", wx=  -3.42056, wy=   3.09722, wz=   0.90113, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Mariana"),
        molu=RotationPole("molu", wx=   7.15693, wy= -10.64662, wz=   0.48161, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Molucca Sea"),
        nhbr=RotationPole("nhbr", wx=   8.82906, wy=  -1.02156, wz=   0.08842, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="New Hebrides"),
        niua=RotationPole("niua", wx= -11.85570, wy=  -1.14366, wz=  -0.68468, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Niuafo'ou"),
        nand=RotationPole("nand", wx=  -0.21477, wy=  -0.33480, wz=   0.12717, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="North Andes"),
        nobi=RotationPole("nobi", wx=  -1.32979, wy=   1.72428, wz=  -2.18054, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="North Bismarck"),
        okho=RotationPole("okho", wx=  -0.02832, wy=  -0.71122, wz=   0.41593, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Okhotsk"),
        okin=RotationPole("okin", wx=  -5.48008, wy=   4.94816, wz=   5.38807, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Okinawa"),
        panm=RotationPole("panm", wx=  -0.39485, wy=  -0.89102, wz=   0.59373, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Panama"),
        shtl=RotationPole("shtl", wx=  -0.49093, wy=  -0.36367, wz=   0.74671, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Shetland"),
        slms=RotationPole("slms", wx=  -3.98638, wy=   4.64771, wz=  -0.30697, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Solomon Sea"),
        sobi=RotationPole("sobi", wx=  24.61380, wy= -15.31478, wz=   3.49783, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="South Bismarck"),
        timo=RotationPole("timo", wx=  -2.66774, wy=   6.13537, wz=  -0.51949, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Timor"),
        tong=RotationPole("tong", wx=  28.87670, wy=   2.26250, wz=  14.04601, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Tonga"),
        wdlr=RotationPole("wdlr", wx=  -3.91010, wy=   4.91215, wz=   0.01096, dwx=float("nan"), dwy=float("nan"), dwz=float("nan"), unit="milliarcsecond per year", description="Woodlark"),  
    )
)


#
# NNR-NUVEL1 plate motion model
#
# Reference: Argus, D.F., and Gordon, R.G. (1991): No-Net-Rotation model of current plate velocities incorporating
#            plate motion model NUVEL-1, Geophysical Research Letters, Vol. 18, No. 11, pp 2039-2042, November 1991,
#            https://doi.org/10.1029/91GL01532
#
#
#    Plate          Lat    Lon       w        RMS   
#                   deg N  deg E     deg/Myr  mm/yr
#    ________________________________________________________________
#    Africa           50.6   -74.0   0.30     30
#    Antarctica       63.0  -115.9   0.25     16
#    Arabia           45.2    -4.4   0.57     46
#    Australia        33.8    33.2   0.68     66
#    Caribbean        25.0   -93.1   0.22      9
#    Cocos            24.5  -115.8   1.58     77
#    Eurasia          50.6  -112.4   0.24     25
#    India            45.5     0.4   0.57     59
#    Juan de Fuca    -27.4    58.1   0.64     20
#    Nazca            47.8  -100.2   0.78     79
#    North America    -2.5   -86.0   0.22     20
#    Pacific         -63.0   107.4   0.67     67
#    PhilippineSea   -39.0   -36.7   0.95     42
#    South America   -25.4  -124.6   0.12     12




