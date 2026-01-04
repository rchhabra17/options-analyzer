from dataclasses import dataclass

from .conventions import OptionParams, OptionType, Greeks
from . import bs


@dataclass(frozen=True)
class OptionLeg:
    params: OptionParams
    vol: float
    qty: float


@dataclass
class Portfolio:
    legs: list[OptionLeg]
    cash: float = 0.0

    def price(self) -> float:
        total = self.cash
        for leg in self.legs:
            total += leg.qty * bs.price(leg.params, leg.vol)
        return total

    def greeks(self) -> Greeks:
        delta = gamma = vega = theta = rho = 0.0
        for leg in self.legs:
            g = bs.greeks(leg.params, leg.vol)
            delta += leg.qty * g.delta
            gamma += leg.qty * g.gamma
            vega += leg.qty * g.vega
            theta += leg.qty * g.theta
            rho += leg.qty * g.rho
        return Greeks(delta=delta, gamma=gamma, vega=vega, theta=theta, rho=rho)

    def payoff_at_expiry(self, spot_T: float) -> float:
        total = self.cash
        for leg in self.legs:
            if leg.params.option_type == OptionType.CALL:
                payoff = max(spot_T - leg.params.strike, 0.0)
            else:
                payoff = max(leg.params.strike - spot_T, 0.0)
            total += leg.qty * payoff
        return total

    def pnl_at_expiry(self, spot_T: float) -> float:
        return self.payoff_at_expiry(spot_T) - self.initial_cost()

    def initial_cost(self) -> float:
        return self.price()
