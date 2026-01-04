from options_analyzer.conventions import OptionParams, OptionType
from options_analyzer.bs import price, greeks

def test_bs_smoke():
    p = OptionParams(
        spot=100.0,
        strike=100.0,
        time=30/365,
        rate=0.05,
        dividend=0.0,
        option_type=OptionType.CALL,
    )
    c = price(p, vol=0.2)
    g = greeks(p, vol=0.2)

    assert c > 0.0
    assert -1.0 <= g.delta <= 1.0
    assert g.gamma >= 0.0
    assert g.vega >= 0.0