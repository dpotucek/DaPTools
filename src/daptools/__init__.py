"""DaPTools - personal utility library for Python programming.

Provides mathematical/physical constants and conversions (mathPhys), file
and string utilities (myTools), solution dilution/mixing calculations
(redeni) and further helpers. Import submodules directly or use the
re-exported functions below.
"""

__version__ = "1.3.0"

from daptools import mathPhys, myTools, sphericalGeodesy  # noqa: F401 - re-export convenience
from daptools.mathPhys import c2f, c2k, deg2rad, decimal2degree, f2c, k2c, rad2deg
from daptools.sphericalGeodesy import (
    calculate_bearing,
    destination_point,
    haversine_distance,
)
from daptools.myTools import (
    contains,
    convert_in_2_mm,
    convert_mm_2_in,
    get_file_extension,
    prepare_counter,
    read_data_file,
    strip_czech_chars,
)

__all__ = [
    "__version__",
    "mathPhys",
    "myTools",
    # mathPhys
    "c2f", "c2k", "deg2rad", "decimal2degree", "f2c", "k2c", "rad2deg",
    # sphericalGeodesy
    "calculate_bearing", "destination_point", "haversine_distance",
    # myTools
    "contains", "convert_in_2_mm", "convert_mm_2_in", "get_file_extension",
    "prepare_counter", "read_data_file", "strip_czech_chars",
]
