"""Find missed clicks in Search Console data."""

from .curve import Curve
from .data import Row, load
from .findings import competing, low_clicks, nearly_there, without_brand

__version__ = "0.1.0"
__all__ = ["Curve", "Row", "competing", "load", "low_clicks", "nearly_there", "without_brand"]
