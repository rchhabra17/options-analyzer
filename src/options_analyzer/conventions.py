# conventions.py
# Global conventions used across the options analyzer.
# Do not violate these assumptions in other modules.

from dataclasses import dataclass
from enum import Enum


# --- Option type -------------------------------------------------------------

class OptionType(Enum):
    CALL = "call"
    PUT = "put"


# --- Core option parameters --------------------------------------------------

@dataclass(frozen=True)
class OptionParams:
    # Spot price of underlying
    spot: float

    # Strike price
    strike: float

    # Time to expiration in YEARS (ACT/365)
    # Example: 30 days -> 30 / 365
    time: float

    # Risk-free rate (annualized, continuous compounding)
    # Example: 5% -> 0.05
    rate: float

    # Continuous dividend yield
    # Example: 2% -> 0.02
    dividend: float

    # Call or put
    option_type: OptionType


# --- Greeks container --------------------------------------------------------

@dataclass(frozen=True)
class Greeks:
    # All greeks are PER YEAR and use standard Black–Scholes definitions
    delta: float
    gamma: float
    vega: float
    theta: float
    rho: float


# --- Numerical constants -----------------------------------------------------

# Small value used to avoid division by zero
EPS = 1e-8

# Reasonable bounds for implied volatility search
MIN_VOL = 1e-6
MAX_VOL = 5.0


# --- Conventions summary -----------------------------------------------------
# - European options only
# - Black–Scholes model
# - Time measured in YEARS
# - Rates, dividend yield, volatility in DECIMAL form
# - Theta returned per YEAR (not per day)
# - P&L at expiration computed separately from mark-to-model price
