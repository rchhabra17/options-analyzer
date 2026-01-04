import streamlit as st
import plotly.graph_objects as go
from options_analyzer import strategies, metrics, plots, scenarios, hedging


def build_portfolio(strategy, params):
    spot = params["spot"]
    t = params["time"]
    r = params["rate"]
    q = params["dividend"]
    vol = params["vol"]
    if strategy == "long_call":
        return strategies.long_call(spot, params["strike"], t, r, q, vol)
    if strategy == "long_put":
        return strategies.long_put(spot, params["strike"], t, r, q, vol)
    if strategy == "covered_call":
        return strategies.covered_call(spot, params["strike"], t, r, q, vol)
    if strategy == "protective_put":
        return strategies.protective_put(spot, params["strike"], t, r, q, vol)
    if strategy == "bull_call_spread":
        return strategies.bull_call_spread(spot, params["k1"], params["k2"], t, r, q, vol)
    if strategy == "bear_put_spread":
        return strategies.bear_put_spread(spot, params["k1"], params["k2"], t, r, q, vol)
    if strategy == "long_straddle":
        return strategies.long_straddle(spot, params["strike"], t, r, q, vol)
    if strategy == "short_straddle":
        return strategies.short_straddle(spot, params["strike"], t, r, q, vol)
    if strategy == "long_strangle":
        return strategies.long_strangle(spot, params["k_put"], params["k_call"], t, r, q, vol)
    if strategy == "short_strangle":
        return strategies.short_strangle(spot, params["k_put"], params["k_call"], t, r, q, vol)
    if strategy == "long_butterfly":
        return strategies.long_butterfly(spot, params["k1"], params["k2"], params["k3"], t, r, q, vol)
    if strategy == "iron_condor":
        return strategies.iron_condor(spot, params["k_put_long"], params["k_put_short"], params["k_call_short"], params["k_call_long"], t, r, q, vol)
    raise ValueError("unknown strategy")


def fmt_val(x, short):
    return round(x, 4) if short else x


def main():
    st.set_page_config(page_title="Options Analyzer", layout="wide")
    st.title("Options Analyzer")
    st.caption("Black-Scholes European options with simple strategy and scenario tools.")

    with st.sidebar:
        st.header("Inputs")
        strategy = st.selectbox("Strategy", ["long_call", "long_put", "covered_call", "protective_put", "bull_call_spread", "bear_put_spread", "long_straddle", "short_straddle", "long_strangle", "short_strangle", "long_butterfly", "iron_condor"])
        spot = st.number_input("Spot", value=100.0, step=1.0)
        time_days = st.number_input("Time to expiry (days)", value=30, step=1, min_value=0)
        rate = st.number_input("Rate (r)", value=0.05, step=0.01, format="%.4f")
        dividend = st.number_input("Dividend (q)", value=0.0, step=0.01, format="%.4f")
        vol = st.number_input("Volatility", value=0.2, step=0.01, format="%.4f", min_value=0.0)
        strikes = {}
        if strategy in {"long_call", "long_put", "covered_call", "protective_put", "long_straddle", "short_straddle"}:
            strikes["strike"] = st.number_input("Strike", value=100.0, step=1.0)
        if strategy in {"bull_call_spread", "bear_put_spread"}:
            strikes["k1"] = st.number_input("K1 (lower)", value=95.0, step=1.0)
            strikes["k2"] = st.number_input("K2 (upper)", value=105.0, step=1.0)
        if strategy in {"long_strangle", "short_strangle"}:
            strikes["k_put"] = st.number_input("Put strike", value=95.0, step=1.0)
            strikes["k_call"] = st.number_input("Call strike", value=105.0, step=1.0)
        if strategy == "long_butterfly":
            strikes["k1"] = st.number_input("K1 (lower)", value=90.0, step=1.0)
            strikes["k2"] = st.number_input("K2 (mid)", value=100.0, step=1.0)
            strikes["k3"] = st.number_input("K3 (upper)", value=110.0, step=1.0)
        if strategy == "iron_condor":
            strikes["k_put_long"] = st.number_input("Put long (lower)", value=90.0, step=1.0)
            strikes["k_put_short"] = st.number_input("Put short", value=95.0, step=1.0)
            strikes["k_call_short"] = st.number_input("Call short", value=105.0, step=1.0)
            strikes["k_call_long"] = st.number_input("Call long (upper)", value=110.0, step=1.0)
        st.subheader("Spot grid")
        pct_low = st.number_input("Pct low", value=0.5, step=0.1)
        pct_high = st.number_input("Pct high", value=1.5, step=0.1)
        step = st.number_input("Step", value=1.0, step=0.5, min_value=0.01)
        st.subheader("Scenarios")
        shock_pct = st.number_input("Spot shock %", value=5.0, step=1.0)
        vol_add = st.number_input("Vol add", value=0.05, step=0.01, format="%.4f")
        days_forward = st.number_input("Days forward", value=7.0, step=1.0, min_value=0.0)
        short_fmt = st.checkbox("Short format", value=True)

    if strategy in {"bull_call_spread", "bear_put_spread"} and not strikes["k1"] < strikes["k2"]:
        st.error("For spreads, require k1 < k2.")
        st.stop()
    if strategy in {"long_strangle", "short_strangle"} and not strikes["k_put"] < strikes["k_call"]:
        st.error("For strangles, require put strike < call strike.")
        st.stop()
    if strategy == "long_butterfly" and not (strikes["k1"] < strikes["k2"] < strikes["k3"]):
        st.error("For butterfly, require k1 < k2 < k3.")
        st.stop()
    if strategy == "iron_condor" and not (strikes["k_put_long"] < strikes["k_put_short"] < spot < strikes["k_call_short"] < strikes["k_call_long"]):
        st.error("For iron condor, require ordered strikes around spot.")
        st.stop()

    params = {"spot": spot, "time": time_days / 365, "rate": rate, "dividend": dividend, "vol": vol}
    params.update(strikes)
    port = build_portfolio(strategy, params)

    price = port.price()
    g = port.greeks()
    cols = st.columns(6)
    for col, label, val in zip(cols, ["Price", "Delta", "Gamma", "Vega", "Theta", "Rho"], [price, g.delta, g.gamma, g.vega, g.theta, g.rho]):
        col.metric(label, fmt_val(val, short_fmt))

    grid = plots.make_spot_grid(spot, pct_low=pct_low, pct_high=pct_high, step=step)
    payoff = metrics.payoff_curve(port, grid)
    pnl = metrics.pnl_curve_at_expiry(port, grid)
    breakevens = [fmt_val(x, short_fmt) for x in metrics.breakevens_at_expiry(port, grid)]
    max_profit, max_loss = metrics.max_profit_loss_at_expiry(port, grid)
    st.write(f"Breakevens: {breakevens}")
    st.write(f"Max profit: {fmt_val(max_profit, short_fmt)}, Max loss: {fmt_val(max_loss, short_fmt)}")

    fig_payoff = plots.plot_payoff_at_expiry(grid, payoff, "Payoff at expiry")
    fig_pnl = plots.plot_pnl_at_expiry(grid, pnl, "PnL at expiry")
    st.plotly_chart(fig_payoff, use_container_width=True)
    st.plotly_chart(fig_pnl, use_container_width=True)

    scenario_defs = {
        "spot_down": {"spot_mult": 1 - shock_pct / 100},
        "spot_up": {"spot_mult": 1 + shock_pct / 100},
        "vol_up": {"vol_add": vol_add},
        "time_fwd": {"days_forward": days_forward},
    }
    scenario_results = scenarios.run_scenarios(port, scenario_defs)
    rows = []
    for name, res in scenario_results.items():
        g = res["greeks"]
        rows.append(
            {
                "scenario": name,
                "price": fmt_val(res["price"], short_fmt),
                "delta": fmt_val(g.delta, short_fmt),
                "gamma": fmt_val(g.gamma, short_fmt),
                "vega": fmt_val(g.vega, short_fmt),
                "theta": fmt_val(g.theta, short_fmt),
                "rho": fmt_val(g.rho, short_fmt),
            }
        )
    st.dataframe(rows, use_container_width=True)

    st.header("Delta-hedged P&L")
    h_cols = st.columns(3)
    realized_vol = h_cols[0].number_input("Realized vol", value=vol, step=0.01, format="%.4f", min_value=0.0)
    n_paths = int(h_cols[1].number_input("Paths", value=1000, step=500, min_value=1))
    steps_sim = int(h_cols[2].number_input("Hedge steps", value=60, step=10, min_value=1))
    sim = hedging.simulate_delta_hedge(port, realized_vol, n_paths=n_paths, steps=steps_sim)
    h_metrics = st.columns(4)
    for col, label, key in zip(h_metrics, ["Mean", "Std", "P5", "P95"], ["mean", "std", "p5", "p95"]):
        col.metric(label, fmt_val(sim[key], short_fmt))
    hist_fig = go.Figure(data=go.Histogram(x=sim["pnls"], nbinsx=30, name="PnL"))
    hist_fig.update_layout(title="Hedged PnL distribution", xaxis_title="PnL", yaxis_title="Count")
    st.plotly_chart(hist_fig, use_container_width=True)
    path = sim["sample_path"]
    path_fig = go.Figure(data=go.Scatter(x=list(range(len(path))), y=path, mode="lines", name="Spot path"))
    path_fig.update_layout(title="Sample underlying path", xaxis_title="Step", yaxis_title="Spot")
    st.plotly_chart(path_fig, use_container_width=True)


if __name__ == "__main__":
    main()
