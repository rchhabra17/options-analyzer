import math

from .conventions import OptionParams, OptionType, EPS, MIN_VOL, MAX_VOL
from .bs import price


def bounds(p: OptionParams) -> tuple[float, float]:
    if p.time <= 0:
        intrinsic = max(p.spot - p.strike, 0.0) if p.option_type == OptionType.CALL else max(p.strike - p.spot, 0.0)
        return intrinsic, intrinsic
    T = p.time
    df_r = math.exp(-p.rate * T)
    df_q = math.exp(-p.dividend * T)
    if p.option_type == OptionType.CALL:
        low = max(0.0, p.spot * df_q - p.strike * df_r)
        high = p.spot * df_q
    else:
        low = max(0.0, p.strike * df_r - p.spot * df_q)
        high = p.strike * df_r
    return low, high


def implied_vol(mkt_price: float, p: OptionParams, vol_low: float = MIN_VOL, vol_high: float = MAX_VOL, tol: float = 1e-8, max_iter: int = 200) -> float:
    low_bound, high_bound = bounds(p)
    if mkt_price < low_bound - EPS or mkt_price > high_bound + EPS:
        raise ValueError(f"market price {mkt_price} outside bounds [{low_bound}, {high_bound}]")
    price_low = price(p, vol_low)
    price_high = price(p, vol_high)
    if price_low > mkt_price:
        return vol_low
    if price_high < mkt_price:
        return vol_high
    low = vol_low
    high = vol_high
    mid = (low + high) * 0.5
    for _ in range(max_iter):
        mid = (low + high) * 0.5
        mid_price = price(p, mid)
        diff = mid_price - mkt_price
        if abs(diff) < tol:
            break
        if diff > 0:
            high = mid
        else:
            low = mid
    return mid
