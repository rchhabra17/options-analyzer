from .conventions import OptionParams, MIN_VOL
from .portfolio import OptionLeg, Portfolio


def shift_portfolio(port: Portfolio, spot_mult: float = 1.0, vol_mult: float = 1.0, vol_add: float = 0.0, days_forward: float = 0.0) -> Portfolio:
    dt = max(0.0, days_forward) / 365.0
    legs = []
    for leg in port.legs:
        p = leg.params
        new_params = OptionParams(spot=p.spot * spot_mult, strike=p.strike, time=max(0.0, p.time - dt), rate=p.rate, dividend=p.dividend, option_type=p.option_type)
        new_vol = max(MIN_VOL, leg.vol * vol_mult + vol_add)
        legs.append(OptionLeg(params=new_params, vol=new_vol, qty=leg.qty))
    return Portfolio(legs=legs, cash=port.cash)


def scenario_summary(port: Portfolio) -> dict:
    return {"price": port.price(), "greeks": port.greeks()}


def run_scenarios(port: Portfolio, scenarios: dict[str, dict]) -> dict[str, dict]:
    results = {"base": scenario_summary(port)}
    for name, kwargs in scenarios.items():
        shifted = shift_portfolio(port, **kwargs)
        results[name] = scenario_summary(shifted)
    return results
