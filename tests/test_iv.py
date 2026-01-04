from options_analyzer.conventions import OptionParams, OptionType
from options_analyzer import bs
from options_analyzer import iv


def test_implied_vol_call_and_put():
    params_call = OptionParams(spot=100.0, strike=105.0, time=0.75, rate=0.03, dividend=0.01, option_type=OptionType.CALL)
    params_put = OptionParams(spot=100.0, strike=105.0, time=0.75, rate=0.03, dividend=0.01, option_type=OptionType.PUT)
    true_vol = 0.25
    mkt_call = bs.price(params_call, true_vol)
    mkt_put = bs.price(params_put, true_vol)
    iv_call = iv.implied_vol(mkt_call, params_call)
    iv_put = iv.implied_vol(mkt_put, params_put)
    assert abs(iv_call - true_vol) < 1e-6
    assert abs(iv_put - true_vol) < 1e-6
