"""Framework for working with enumerations

Description:
------------

Custom enumerations used for structured names. You can add your own enumerations in your own application by importing
`register_enum` and using that to register your own enums.

References:

[1] RINEX Version 3.04 (2018): RINEX The receiver independent exchange format version 3.04, November 23, 2018


Example:
--------

Create your own enumeration:

    from midgard.collections.enums import register_enum

    @register_enum("reference_ellipsoid")
    class ReferenceEllipsoid(enum.IntEnum):

        wgs84 = 1
        grs80 = 2
        wgs72 = 3


Use enumerations in your code:

    from midgard.collections import enums
    enums.get_value("gnss_freq_G", "L1")
    enums.get_value("gnss_freq_G", "L1") + 1

    enums.get_enum("gnss_freq_G")
    enums.get_enum("gnss_freq_G").L1
    enums.get_enum("gnss_freq_G").L1 + 1

    enums.gnss_freq_G.L1
    enums.gnss_freq_G.L1 * 2
"""

# Standard library imports
import colorama
import enum
from typing import Any, Callable, Dict, List

# Midgard imports
from midgard.dev import exceptions


# Dictionary of Enumerations. Populated by the @register_enum-decorators.
_ENUMS: Dict[str, enum.EnumMeta] = dict()


class NotGiven:
    """Dummy class used as a marker for a argument not given, used instead of None because None is valid value"""

    pass


def register_enum(name: str) -> Callable[[enum.EnumMeta], enum.EnumMeta]:
    """Register a named Enumeration

    This allows for getting Enumerations with the get_enum-function.

    Args:
        name:  Name used for Enumeration.

    Returns:
        Decorator that registers an Enumeration.
    """

    def register_decorator(enum_cls: enum.EnumMeta) -> enum.EnumMeta:
        _ENUMS[name] = enum_cls
        globals()[name] = enum_cls
        return enum_cls

    return register_decorator


def enums() -> List[str]:
    """Return a list of available enums

    Returns:
        Names of available enums.
    """
    return sorted(_ENUMS)


def get_enum(name: str) -> enum.EnumMeta:
    """Return a named Enumeration

    Names are defined by the @register_enum-decorator. If the name-parameter is not a valid enum, the function will
    raise an UnknownEnumError and list the available enumerations.

    Args:
        name:  Name used for Enumeration.

    Returns:
        Enumeration with the given name.
    """
    try:
        return _ENUMS[name]
    except KeyError:
        valid_enums = ", ".join(e for e in _ENUMS)
        raise exceptions.UnknownEnumError(
            f"Enumeration '{name}' is not defined. Available enumerations are {valid_enums}."
        ) from None


def get_value(name: str, value: str, default: Any = NotGiven) -> enum.Enum:
    """Return the value of a named Enumeration

    Names are defined by the @register_enum-decorator.

    Args:
        name:     Name used for Enumeration.
        value:    Value of Enumeration.
        default:  Optional object returned if enumeration does not contain value

    Returns:
        Value of enumeration with the given name.
    """
    try:
        return get_enum(name)[value]
    except KeyError:
        if default is NotGiven:
            valid_values = ", ".join(v.name for v in get_enum(name))  # type: ignore
            raise ValueError(
                f"Value '{value}' is not valid for a {name}-enumeration. Valid values are {valid_values}."
            ) from None
        else:
            return default


def has_value(name: str, value: str) -> bool:
    """Check whether a named Enumeration defines a given value

    Args:
        name:     Name used for Enumeration.
        value:    Value of Enumeration.

    Returns:
        True if Enumeration defines value, False otherwise
    """
    return value in get_enum(name).__members__


#
# ENUMS
#
@register_enum("exit_status")
class ExitStatus(int, enum.Enum):
    """Exit status definition"""

    ok = 0
    skip = 1  # TODO: break can not be used.
    warn = 2
    error = 3
    fatal = 4


@register_enum("log_level")
class LogLevel(int, enum.Enum):
    """Levels used when deciding how much log output to show"""

    all = enum.auto()
    debug = enum.auto()
    info = enum.auto()
    warn = enum.auto()
    error = enum.auto()
    fatal = enum.auto()
    none = enum.auto()


@register_enum("log_color")
class LogColor(str, enum.Enum):
    """Colors used when logging"""

    warn = colorama.Fore.YELLOW
    error = colorama.Fore.RED
    fatal = colorama.Style.BRIGHT + colorama.Fore.RED


@register_enum("write_level")
class WriteLevel(enum.IntEnum):
    """Levels used when deciding which fields of a dataset and other information to write to disk"""

    detail = enum.auto()
    analysis = enum.auto()
    operational = enum.auto()


## Define relation between GNSS frequency number and GNSS frequency name (RINEX format definition)
#
#  References: RINEX 3.04 format [1], section 5.1
#
# Overview over frequency number (1 .. 9) and observation code dependent on GNSS with the GNSS RINEX identifiers:
#
#  C = Beidou
#  E = Galileo
#  G = GPS
#  I = IRNSS
#  J = QZSS
#  S = SBAS
# __________________________________
#  freq |  C     E    G   I   J   S
# ______|___________________________
#   1   |  B1    E1   L1      L1  L1
#   2   |  B1_2       L2      L2
#   5   |  B2a   E5a  L5  L5  L5  L5
#   6   |  B3    E6           L6
#   7   |  B2b   E5b
#   8   |  B2    E5
#   9   |                 S
# ______|___________________________


@register_enum("gnss_num2freq_C")
class BeidouFreqNum2Freq(str, enum.Enum):
    """BeiDou RINEX frequency number to RINEX frequency name"""
    f1 = "B1"
    f2 = "B1_2"
    f5 = "B2a"
    f6 = "B3"
    f7 = "B2b"
    f8 = "B2"


@register_enum("gnss_num2freq_E")
class GalileoFreqNum2Freq(str, enum.Enum):
    """Galileo RINEX frequency number to RINEX frequency name"""
    f1 = "E1"
    f5 = "E5a"
    f6 = "E6"
    f7 = "E5b"
    f8 = "E5"


@register_enum("gnss_num2freq_G")
class GpsFreqNum2Freq(str, enum.Enum):
    """GPS RINEX frequency number to RINEX frequency name"""
    f1 = "L1"
    f2 = "L2"
    f5 = "L5"


@register_enum("gnss_num2freq_R")
class GlonassFreqNum2Freq(str, enum.Enum):
    """GLONASS RINEX frequency number to RINEX frequency name"""
    f1 = "G1"
    f2 = "G2"
    f3 = "G3"
    f4 = "G1a"
    f6 = "G2a"


@register_enum("gnss_num2freq_I")
class IrnssFreqNum2Freq(str, enum.Enum):
    """IRNSS RINEX frequency number to RINEX frequency name"""
    f5 = "L5"
    f9 = "S"


@register_enum("gnss_num2freq_J")
class QzssFreqNum2Freq(str, enum.Enum):
    """QZSS RINEX frequency number to RINEX frequency name"""
    f1 = "L1"
    f2 = "L2"
    f5 = "L5"
    f6 = "L6"


@register_enum("gnss_num2freq_S")
class SbasFreqNum2Freq(str, enum.Enum):
    """SBAS RINEX frequency number to RINEX frequency name"""
    f1 = "L1"
    f5 = "L5"


## GNSS frequencies
#
#  Unit: \f$ s^{-1} \f$.
#
#  References: RINEX 3.04 format [1], section 5.1
#
@register_enum("gnss_freq_C")
class BeidouFrequency(float, enum.Enum):
    """BeiDou frequencies in Hz"""

    B1 = f1 = 1575.42e6
    B1_2 = f2 = 1561.098e6
    B2a = f5 = 1176.45e6
    B2b = f7 = 1207.14e6
    B2 = f8 = 1191.795e6
    B3 = f6 = 1268.52e6


@register_enum("gnss_freq_E")
class GalileoFrequency(float, enum.Enum):
    """Galileo frequencies in Hz"""

    E1 = f1 = 1575.42e6
    E5 = f8 = 1191.795e6
    E5a = f5 = 1176.45e6
    E5b = f7 = 1207.140e6
    E6 = f6 = 1278.75e6


@register_enum("gnss_freq_G")
class GpsFrequency(float, enum.Enum):
    """GPS frequencies in Hz"""

    L1 = f1 = 1575.42e6
    L2 = f2 = 1227.60e6
    L5 = f5 = 1176.45e6


@register_enum("gnss_freq_I")
class IrnssFrequency(float, enum.Enum):
    """IRNSS frequencies in Hz"""

    L5 = f5 = 1176.45e6
    S = f9 = 2492.028e6


@register_enum("gnss_freq_J")
class QzssFrequency(float, enum.Enum):
    """QZSS frequencies in Hz"""

    L1 = f1 = 1575.42e6
    L2 = f2 = 1227.60e6
    L5 = f5 = 1176.45e6
    L6 = f6 = 1278.75e6


@register_enum("gnss_freq_S")
class SbasFrequency(float, enum.Enum):
    """SBAS frequencies in Hz"""

    L1 = f1 = 1575.42e6
    L5 = f5 = 1176.45e6


## RINEX GNSS identifier to GNSS name
#
#  References: RINEX 3.04 format [1], section 5.1
#
@register_enum("gnss_id_to_name")
class GnssIdToName(str, enum.Enum):
    """RINEX GNSS identifier to GNSS name"""

    C = "BeiDou"
    E = "Galileo"
    G = "GPS"
    I = "IRNSS"
    J = "QZSS"
    R = "GLONASS"
    S = "SBAS"


@register_enum("gnss_name_to_id")
class GnssNameToId(str, enum.Enum):
    """GNSS name to RINEX GNSS identifier"""

    beidou = "C"
    galileo = "E"
    gps = "G"
    irnss = "I"
    qzss = "J"
    glonass = "R"
    sbas = "S"


@register_enum("gnss_3digit_id_to_id")
class Gnss3DigitIdToId(str, enum.Enum):
    """RINEX GNSS 3-digit identifier to RINEX GNSS identifier"""

    BDS = "C"
    GAL = "E"
    GPS = "G"
    IRN = "I"
    QZS = "J"
    GLO = "R"


@register_enum("gnss_id_to_3digit_id")
class GnssIdTo3DigitId(str, enum.Enum):
    """RINEX GNSS RINEX identifier to GNSS 3-digit identifier"""

    C = "BDS"
    E = "GAL"
    G = "GPS"
    I = "IRN"
    J = "QZS"
    R = "GLO"


@register_enum("gnss_id_to_reference_system")
class GnssIdToReferenceSystem(str, enum.Enum):
    """RINEX GNSS RINEX identifier to relevant GNSS reference system name"""

    C = "cgcs2000"
    E = "gtrf"
    G = "wgs84"
    I = "wgs84"
    J = "jgs"
    R = "pz_90"


@register_enum("two_char_2_four_char_plate_tectonic_name")
class TwoChar2FourCharPlateTectonicName(str, enum.Enum):
    """Conversion from 2-character plate tectonic name to 4-character names
    
    The 2-character plate tectonic names are based on following paper:
    
        Bird, P. (2003), An updated digital model of plate boundaries, Geochem. Geophys. Geosyst., 4, 1027, 
        doi:10.1029/2001GC000252, 3. 
        
    The 4-character plate tectonic names are partly based on the paper:
    
        Altamimi, Z., Métivier, L., Rebischung, P., Collilieux, X., Chanard, K., & Barnéoud, J. (2023). ITRF2020 plate
        motion model. Geophysical Research Letters, 50, e2023GL106373. https://doi.org/10.1029/2023GL106373
        
    and the other 4-charactre names are self-invented.
    
    Note: Underscore for all 2-character plate names are used, because 'as' and 'in' are official Python variables
          and can not be used here.
    """
    as_ = "aegs"  # Aegean Sea      
    af_ = "nubi"  # Africa/Nubia  
    ap_ = "altp"  # Altiplano  
    am_ = "amur"  # Amur    
    at_ = "antl"  # Anatolia  
    an_ = "anta"  # Antarctica      
    ar_ = "arab"  # Arabia    
    au_ = "aust"  # Australia (+ Capricorn and Macquarie)  
    br_ = "blrf"  # Balmoral Reef   
    bs_ = "bans"  # Banda Sea     
    bh_ = "birh"  # Birds Head      
    bu_ = "burm"  # Burma    
    ca_ = "carb"  # Caribbean  
    cl_ = "carl"  # Caroline   
    co_ = "coco"  # Cocos    
    cr_ = "conr"  # Conway Reef     
    ea_ = "easr"  # Easter   
    eu_ = "eura"  # Eurasia  
    ft_ = "futu"  # Futuna   
    gp_ = "galp"  # Galapagos
    in_ = "indi"  # India    
    jz_ = "jufe"  # Juan Fernandez  
    jf_ = "juan"  # Juan de Fuca 
    ke_ = "kerm"  # Kermadec   
    mn_ = "manu"  # Manus      
    mo_ = "maok"  # Maoke      
    ma_ = "mari"  # Mariana    
    ms_ = "molu"  # Molucca Sea     
    nz_ = "nazc"  # Nazca     
    nh_ = "nhbr"  # New Hebrides    
    ni_ = "niua"  # Niuafo'ou  
    na_ = "noam"  # North America   
    nd_ = "nand"  # North Andes  
    nb_ = "nobi"  # North Bismarck  
    ok_ = "okho"  # Okhotsk 
    on_ = "okin"  # Okinawa 
    pa_ = "pcfc"  # Pacific 
    pm_ = "panm"  # Panama 
    ps_ = "phil"  # Philippine Sea  
    ri_ = "rive"  # Rivera
    sw_ = "sand"  # Sandwich
    sc_ = "scot"  # Scotia
    sl_ = "shtl"  # Shetland
    ss_ = "slms"  # Solomon Sea  
    so_ = "soma"  # Somalia (+ Lwandle)
    sa_ = "soam"  # South America (+ Sur) 
    sb_ = "sobi"  # South Bismarck  
    su_ = "sund"  # Sunda
    ti_ = "timo"  # Timor
    to_ = "tong"  # Tonga
    wl_ = "wdlr"  # Woodlark
    ya_ = "yang"  # Yangtze
    

## Reference system name to EPSG code
#
#  References: http://epsg.io
#
@register_enum("ref_sys_name_to_epsg")
class RefSysNameToEpsg(str, enum.Enum):
    """Reference system name to EPSG code"""

    igs05 = 4896   # IGS05/EPSG9010 is not implemented in pyproj. ITRF2005 should be used instead.
    igs08 = 5332   # IGS08/EPSG6934 is not implemented in pyproj. ITRF2008 should be used instead.
    igs14 = 7789   # IGS14/EPSG8227 is not implemented in pyproj. ITRF2014 should be used instead.
    igb14 = 7789   # IGb14/EPSG9379 is not implemented in pyproj. ITRF2014 should be used instead.
    igs20 = 9988   # IGS20/EPSG10177 is not implemented in pyproj. ITRF2020 should be used instead.
    igb20 = 9988   # IGb20/EPSG10184 is not implemented in pyproj. ITRF2020 should be used instead.
    igc20 = 9988   # IGc20 not implemented in pyproj. ITRF2020 should be used instead.
    itrf2008 = 5332
    itrf2014 = 7789
    itrf2020 = 9988
    etrs89 = 4936
    etrs89_dnk = 10890
    euref89 = 4936  # EUREF89 is the same as ETRS89.
    euref_fin = 10688
    sweref99 = 4378
    
# Examples

# from midgard.collections import enums
# enums.get_value("gnss_freq_G", "L1")
# enums.get_value("gnss_freq_G", "L1").value
# enums.get_value("gnss_freq_G", "L1") + 1

# enums.get_enum("gnss_freq_G")
# enums.get_enum("gnss_freq_G").L1
# enums.get_enum("gnss_freq_G").L1.value
# enums.get_enum("gnss_freq_G").L1 + 1

# enums.gnss_freq_G.L1
# enums.gnss_freq_G.L1 * 2
