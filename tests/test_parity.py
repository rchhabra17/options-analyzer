import math
from options_analyzer.conventions import OptionParams, OptionType
from options_analyzer.bs import price

def test_put_call_parity():
    S = 100.0
    K = 105.0
    T = 45/365
    r = 0.04
    q = 0.01
    vol = 0.25

    c = price(OptionParams(S, K, T, r, q, OptionType.CALL), vol)
    p = price(OptionParams(S, K, T, r, q, OptionType.PUT), vol)

    lhs = c - p
    rhs = S * math.exp(-q * T) - K * math.exp(-r * T)

    assert abs(lhs - rhs) < 1e-6
