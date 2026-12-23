import streamlit as st

from charts import price_chart
from signals import analyse, backtest, direction, get_candles

st.set_page_config(page_title="NEXUS AI Trade Board", layout="wide")
st.title("NEXUS AI Trade Board")

symbol = st.sidebar.selectbox("Coin", ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"])
interval = st.sidebar.selectbox("Timeframe", ["1m", "5m", "15m", "1h"])
need = st.sidebar.slider("Minimum score for a signal", 2, 6, 4)


@st.fragment(run_every=10)
def board():
    try:
        d, names = analyse(get_candles(symbol, interval))
    except Exception as e:
        st.error(f"Could not load data. Check your internet. ({e})")
        return

    last = d.iloc[-1]
    side = int(direction(last.score, need))
    label, color = {1: ("▲ UP", "#16a34a"), -1: ("▼ DOWN", "#dc2626"), 0: ("WAIT", "#6b7280")}[side]
    st.markdown(f"<div style='background:{color};color:white;font-size:2.6rem;text-align:center;"
                f"padding:.6rem;border-radius:12px'>{label}</div>", unsafe_allow_html=True)

    trades, win = backtest(d, need)
    a, b, c, e = st.columns(4)
    a.metric("Price", f"{last.close:,.4f}")
    b.metric("Score", f"{int(last.score):+d} / {len(names)}")
    c.metric("Past win rate", f"{win:.1f}%")
    e.metric("Signals tested", trades)

    if side:
        st.write(f"Stop loss: **{last.close - side * 1.5 * last.atr:,.4f}**, "
                 f"Take profit: **{last.close + side * 3 * last.atr:,.4f}**")

    st.plotly_chart(price_chart(d), use_container_width=True)
    words = {1: "🟢 Up", -1: "🔴 Down", 0: "⚪ Neutral"}
    st.table({"Strategy": names, "Vote": [words[int(last[n])] for n in names]})
    st.caption("Not financial advice. Win rate is only the next candle's direction on past data, without fees.")


board()
