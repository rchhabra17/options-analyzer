
from options_analyzer.conventions import OptionParams, OptionType
from options_analyzer.bs import price, greeks

def test_delta_matches_fd():
    base = OptionParams(
        spot=100.0, strike=100.0, time=60/365,
        rate=0.03, dividend=0.0, option_type=OptionType.CALL
    )
    vol = 0.2
    eps = 1e-4

    up = OptionParams(base.spot*(1+eps), base.strike, base.time, base.rate, base.dividend, base.option_type)
    dn = OptionParams(base.spot*(1-eps), base.strike, base.time, base.rate, base.dividend, base.option_type)

    fd = (price(up, vol) - price(dn, vol)) / (up.spot - dn.spot)
    d = greeks(base, vol).delta

    assert abs(fd - d) < 1e-3
