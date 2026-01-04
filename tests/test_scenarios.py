from options_analyzer import strategies, scenarios


def test_scenarios_spot_and_vol_and_time():
    spot = 100.0
    strike = 100.0
    time = 0.5
    rate = 0.01
    dividend = 0.0
    vol = 0.2
    port = strategies.long_call(spot, strike, time, rate, dividend, vol)
    res = scenarios.run_scenarios(port, {"spot_up": {"spot_mult": 1.05}})
    base_price = res["base"]["price"]
    spot_up_price = res["spot_up"]["price"]
    assert spot_up_price > base_price
    delta = res["base"]["greeks"].delta
    assert 0.0 < delta < 1.0
    res_vol = scenarios.run_scenarios(port, {"vol_up": {"vol_add": 0.05}})
    assert res_vol["vol_up"]["price"] > base_price
    shifted = scenarios.shift_portfolio(port, days_forward=10.0)
    assert all(l.params.time >= 0.0 for l in shifted.legs)
    assert shifted.legs[0].params.time < port.legs[0].params.time
