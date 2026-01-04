import plotly.graph_objects as go


def make_spot_grid(spot: float, pct_low: float = 0.5, pct_high: float = 1.5, step: float = 1.0) -> list[float]:
    step = abs(step) if step != 0 else 1.0
    start = spot * pct_low
    end = spot * pct_high
    spots = []
    x = start
    while x <= end + 1e-12:
        spots.append(x)
        x += step
    if len(spots) < 2:
        spots.append(end)
    return spots


def _add_zero_line(fig: go.Figure, spots: list[float]) -> None:
    if not spots:
        return
    fig.add_shape(type="line", x0=min(spots), x1=max(spots), y0=0, y1=0, line=dict(color="gray", width=1, dash="dash"))


def plot_payoff_at_expiry(spots: list[float], payoff: list[float], title: str) -> go.Figure:
    fig = go.Figure(data=go.Scatter(x=spots, y=payoff, mode="lines", name="Payoff"))
    fig.update_layout(title=title, xaxis_title="Spot at Expiry", yaxis_title="Value")
    _add_zero_line(fig, spots)
    return fig


def plot_pnl_at_expiry(spots: list[float], pnl: list[float], title: str) -> go.Figure:
    fig = go.Figure(data=go.Scatter(x=spots, y=pnl, mode="lines", name="PnL"))
    fig.update_layout(title=title, xaxis_title="Spot at Expiry", yaxis_title="Value")
    _add_zero_line(fig, spots)
    return fig


def plot_two_curves(spots: list[float], y1: list[float], name1: str, y2: list[float], name2: str, title: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=spots, y=y1, mode="lines", name=name1))
    fig.add_trace(go.Scatter(x=spots, y=y2, mode="lines", name=name2))
    fig.update_layout(title=title, xaxis_title="Spot at Expiry", yaxis_title="Value")
    _add_zero_line(fig, spots)
    return fig
