from .portfolio import Portfolio


def payoff_curve(port: Portfolio, spots: list[float]) -> list[float]:
    return [port.payoff_at_expiry(s) for s in spots]


def pnl_curve_at_expiry(port: Portfolio, spots: list[float]) -> list[float]:
    cost = port.initial_cost()
    return [port.payoff_at_expiry(s) - cost for s in spots]


def breakevens_at_expiry(port: Portfolio, spots: list[float]) -> list[float]:
    pnls = pnl_curve_at_expiry(port, spots)
    bes = []
    for i in range(len(spots) - 1):
        s1, s2 = spots[i], spots[i + 1]
        p1, p2 = pnls[i], pnls[i + 1]
        if p1 == 0:
            bes.append(s1)
        if p1 * p2 < 0:
            t = -p1 / (p2 - p1)
            bes.append(s1 + t * (s2 - s1))
    return sorted(set(round(be, 12) for be in bes))


def max_profit_loss_at_expiry(port: Portfolio, spots: list[float]) -> tuple[float, float]:
    pnls = pnl_curve_at_expiry(port, spots)
    return max(pnls), min(pnls)
