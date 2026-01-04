import math

from .conventions import OptionParams, OptionType, Greeks, EPS


def _norm_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2)))


def _intrinsic(params: OptionParams) -> float:
    if params.option_type == OptionType.CALL:
        return max(params.spot - params.strike, 0.0)
    return max(params.strike - params.spot, 0.0)


def _d1_d2(params: OptionParams, vol: float) -> tuple[float, float]:
    T = max(params.time, EPS)
    sqrtT = math.sqrt(T)
    df_r = math.exp(-params.rate * T)
    df_q = math.exp(-params.dividend * T)
    F = params.spot * df_q / df_r
    d1 = (math.log(F / params.strike) + 0.5 * vol * vol * T) / (vol * sqrtT)
    d2 = d1 - vol * sqrtT
    return d1, d2


def price(params: OptionParams, vol: float) -> float:
    if params.time <= 0 or vol <= 0:
        return _intrinsic(params)
    T = params.time
    df_r = math.exp(-params.rate * T)
    df_q = math.exp(-params.dividend * T)
    d1, d2 = _d1_d2(params, vol)
    if params.option_type == OptionType.CALL:
        return params.spot * df_q * _norm_cdf(d1) - params.strike * df_r * _norm_cdf(d2)
    return params.strike * df_r * _norm_cdf(-d2) - params.spot * df_q * _norm_cdf(-d1)


def greeks(params: OptionParams, vol: float) -> Greeks:
    if params.time <= 0 or vol <= 0:
        return Greeks(delta=0.0, gamma=0.0, vega=0.0, theta=0.0, rho=0.0)
    T = params.time
    sqrtT = math.sqrt(T)
    df_r = math.exp(-params.rate * T)
    df_q = math.exp(-params.dividend * T)
    d1, d2 = _d1_d2(params, vol)
    pdf = _norm_pdf(d1)
    delta_call = df_q * _norm_cdf(d1)
    delta_put = delta_call - df_q
    gamma = df_q * pdf / (max(params.spot, EPS) * vol * sqrtT)
    vega = params.spot * df_q * pdf * sqrtT
    theta_common = -params.spot * df_q * pdf * vol / (2 * sqrtT)
    if params.option_type == OptionType.CALL:
        theta = theta_common + params.dividend * params.spot * df_q * _norm_cdf(d1) - params.rate * params.strike * df_r * _norm_cdf(d2)
        rho = params.strike * T * df_r * _norm_cdf(d2)
        delta = delta_call
    else:
        theta = theta_common - params.dividend * params.spot * df_q * _norm_cdf(-d1) + params.rate * params.strike * df_r * _norm_cdf(-d2)
        rho = -params.strike * T * df_r * _norm_cdf(-d2)
        delta = delta_put
    return Greeks(delta=delta, gamma=gamma, vega=vega, theta=theta, rho=rho)
