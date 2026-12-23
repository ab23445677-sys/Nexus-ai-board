import plotly.graph_objects as go


def price_chart(d):
    d = d.tail(120)
    fig = go.Figure(go.Candlestick(x=d.time, open=d.open, high=d.high, low=d.low, close=d.close, name="قیمت"))
    for col, color in [("ema9", "#e0a100"), ("ema21", "#3b82f6"), ("vwap", "#a855f7")]:
        fig.add_scatter(x=d.time, y=d[col], name=col.upper(), line=dict(color=color, width=1.3))
    fig.update_layout(height=430, margin=dict(l=0, r=0, t=10, b=0), xaxis_rangeslider_visible=False,
                      legend=dict(orientation="h"))
    return fig
