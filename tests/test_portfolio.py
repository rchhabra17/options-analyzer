from options_analyzer.conventions import OptionParams, OptionType
from options_analyzer import bs, portfolio


def test_single_call_portfolio():
    params = OptionParams(spot=100.0, strike=95.0, time=0.5, rate=0.02, dividend=0.01, option_type=OptionType.CALL)
    vol = 0.3
    leg = portfolio.OptionLeg(params=params, vol=vol, qty=1.0)
    pf = portfolio.Portfolio(legs=[leg], cash=0.0)
    model_price = bs.price(params, vol)
    model_greeks = bs.greeks(params, vol)
    assert abs(pf.price() - model_price) < 1e-12
    g = pf.greeks()
    assert abs(g.delta - model_greeks.delta) < 1e-12
    assert abs(g.gamma - model_greeks.gamma) < 1e-12
    assert abs(g.vega - model_greeks.vega) < 1e-12
    assert abs(g.theta - model_greeks.theta) < 1e-12
    assert abs(g.rho - model_greeks.rho) < 1e-12
    assert pf.payoff_at_expiry(90.0) == 0.0
    assert pf.payoff_at_expiry(110.0) == 15.0


def test_call_vertical_spread_payoff():
    params_k1 = OptionParams(spot=100.0, strike=95.0, time=0.5, rate=0.02, dividend=0.01, option_type=OptionType.CALL)
    params_k2 = OptionParams(spot=100.0, strike=105.0, time=0.5, rate=0.02, dividend=0.01, option_type=OptionType.CALL)
    vol = 0.25
    long_leg = portfolio.OptionLeg(params=params_k1, vol=vol, qty=1.0)
    short_leg = portfolio.OptionLeg(params=params_k2, vol=vol, qty=-1.0)
    pf = portfolio.Portfolio(legs=[long_leg, short_leg], cash=0.0)
    assert pf.payoff_at_expiry(90.0) == 0.0
    assert pf.payoff_at_expiry(100.0) == 5.0
    assert pf.payoff_at_expiry(120.0) == 10.0
