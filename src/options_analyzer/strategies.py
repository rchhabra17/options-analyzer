from .conventions import OptionParams, OptionType
from .portfolio import OptionLeg, Portfolio


def _call(spot, strike, time, rate, dividend, vol, qty):
    params = OptionParams(spot=spot, strike=strike, time=time, rate=rate, dividend=dividend, option_type=OptionType.CALL)
    return OptionLeg(params=params, vol=vol, qty=qty)


def _put(spot, strike, time, rate, dividend, vol, qty):
    params = OptionParams(spot=spot, strike=strike, time=time, rate=rate, dividend=dividend, option_type=OptionType.PUT)
    return OptionLeg(params=params, vol=vol, qty=qty)


def long_call(spot, strike, time, rate, dividend, vol) -> Portfolio:
    return Portfolio(legs=[_call(spot, strike, time, rate, dividend, vol, 1.0)])


def long_put(spot, strike, time, rate, dividend, vol) -> Portfolio:
    return Portfolio(legs=[_put(spot, strike, time, rate, dividend, vol, 1.0)])


def covered_call(spot, strike, time, rate, dividend, vol) -> Portfolio:
    return Portfolio(legs=[_call(spot, strike, time, rate, dividend, vol, -1.0)], cash=spot)


def protective_put(spot, strike, time, rate, dividend, vol) -> Portfolio:
    return Portfolio(legs=[_put(spot, strike, time, rate, dividend, vol, 1.0)], cash=spot)


def bull_call_spread(spot, k_long, k_short, time, rate, dividend, vol) -> Portfolio:
    return Portfolio(legs=[_call(spot, k_long, time, rate, dividend, vol, 1.0), _call(spot, k_short, time, rate, dividend, vol, -1.0)])


def bear_put_spread(spot, k_short, k_long, time, rate, dividend, vol) -> Portfolio:
    return Portfolio(legs=[_put(spot, k_short, time, rate, dividend, vol, -1.0), _put(spot, k_long, time, rate, dividend, vol, 1.0)])


def long_straddle(spot, strike, time, rate, dividend, vol) -> Portfolio:
    return Portfolio(legs=[_call(spot, strike, time, rate, dividend, vol, 1.0), _put(spot, strike, time, rate, dividend, vol, 1.0)])


def short_straddle(spot, strike, time, rate, dividend, vol) -> Portfolio:
    return Portfolio(legs=[_call(spot, strike, time, rate, dividend, vol, -1.0), _put(spot, strike, time, rate, dividend, vol, -1.0)])


def long_strangle(spot, k_put, k_call, time, rate, dividend, vol) -> Portfolio:
    return Portfolio(legs=[_put(spot, k_put, time, rate, dividend, vol, 1.0), _call(spot, k_call, time, rate, dividend, vol, 1.0)])


def short_strangle(spot, k_put, k_call, time, rate, dividend, vol) -> Portfolio:
    return Portfolio(legs=[_put(spot, k_put, time, rate, dividend, vol, -1.0), _call(spot, k_call, time, rate, dividend, vol, -1.0)])


def long_butterfly(spot, k1, k2, k3, time, rate, dividend, vol) -> Portfolio:
    return Portfolio(legs=[_call(spot, k1, time, rate, dividend, vol, 1.0), _call(spot, k2, time, rate, dividend, vol, -2.0), _call(spot, k3, time, rate, dividend, vol, 1.0)])


def iron_condor(spot, k_put_long, k_put_short, k_call_short, k_call_long, time, rate, dividend, vol) -> Portfolio:
    return Portfolio(legs=[_put(spot, k_put_long, time, rate, dividend, vol, 1.0), _put(spot, k_put_short, time, rate, dividend, vol, -1.0), _call(spot, k_call_short, time, rate, dividend, vol, -1.0), _call(spot, k_call_long, time, rate, dividend, vol, 1.0)])
