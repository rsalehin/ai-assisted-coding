"""Spectral index of a radio source: the finished package."""

from .simulate import FREQ, REL_ERR, simulate_spectrum
from .spectral_index import NU0, fit_spectral_index

__all__ = [
    "FREQ",
    "NU0",
    "REL_ERR",
    "fit_spectral_index",
    "simulate_spectrum",
]
