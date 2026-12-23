import streamlit as st

from charts import price_chart
from signals import analyse, backtest, direction, get_candles

st.set_page_config(page_title="NEXUS AI ٹریڈ بورڈ", layout="wide")
st.title("NEXUS AI ٹریڈ بورڈ")

symbol = st.sidebar.selectbox("کوائن", ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"])
interval = st.sidebar.selectbox("ٹائم فریم", ["1m", "5m", "15m", "1h"])
need = st.sidebar.slider("سگنل کے لیے کم از کم اسکور", 2, 6, 4)


@st.fragment(run_every=10)
def board():
    try:
        d, names = analyse(get_candles(symbol, interval))
    except Exception as e:
        st.error(f"ڈیٹا نہیں ملا۔ انٹرنیٹ چیک کریں۔ ({e})")
        return

    last = d.iloc[-1]
    side = int(direction(last.score, need))
    label, color = {1: ("▲ UP", "#16a34a"), -1: ("▼ DOWN", "#dc2626"), 0: ("انتظار کریں", "#6b7280")}[side]
    st.markdown(f"<div style='background:{color};color:white;font-size:2.6rem;text-align:center;"
                f"padding:.6rem;border-radius:12px'>{label}</div>", unsafe_allow_html=True)

    trades, win = backtest(d, need)
    a, b, c, e = st.columns(4)
    a.metric("قیمت", f"{last.close:,.4f}")
    b.metric("اسکور", f"{int(last.score):+d} / {len(names)}")
    c.metric("پچھلا ون ریٹ", f"{win:.1f}%")
    e.metric("ٹیسٹ شدہ سگنل", trades)

    if side:
        st.write(f"اسٹاپ لاس: **{last.close - side * 1.5 * last.atr:,.4f}**، "
                 f"ٹیک پرافٹ: **{last.close + side * 3 * last.atr:,.4f}**")

    st.plotly_chart(price_chart(d), use_container_width=True)
    words = {1: "🟢 اوپر", -1: "🔴 نیچے", 0: "⚪ غیر جانبدار"}
    st.table({"حکمتِ عملی": names, "رائے": [words[int(last[n])] for n in names]})
    st.caption("یہ مالی مشورہ نہیں۔ ون ریٹ صرف پچھلے ڈیٹا پر اگلی کینڈل کی سمت ہے، فیس کے بغیر۔")


board()
