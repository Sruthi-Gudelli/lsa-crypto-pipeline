""" LSA Crypto Market Dashboard (Streamlit). """

from __future__ import annotations
import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st 
import plotly.express as px 

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "crypto.db"

st.set_page_config(page_title="LSA Crypto Market Pipeline", page_icon="📈", layout="wide")

# ----------------------------------------------------------------------------------- Data Loading
@st.cache_data(ttl=600)
def load_data() -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query("SELECT * FROM crypto_prices", conn)
    df["extracted_at"] = pd.to_datetime(df["extracted_at"], utc=True)
    df["last_updated"] = pd.to_datetime(df["last_updated"], utc=True, errors="coerce")
    return df.sort_values(["coin_id", "extracted_at"])

def human(n: float) -> str:
    """Format large numbers: 1.23T, 45.6B, 7.8M."""
    for unit, size in (("T", 1e12), ("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(n) >= size:
            return f"{n / size:,.2f}{unit}"
    return f"{n:,.2f}"

if not DB_PATH.exists():
    st.error("Database not found. Run `python src/pipeline.py` first, then refresh.")
    st.stop()

df = load_data()
if df.empty:
    st.warning("The database is empty. Run the pipeline to collect some snapshots.")
    st.stop()

latest_ts = df["extracted_at"].max()
latest = df[df["extracted_at"] == latest_ts].sort_values("market_cap_rank")


# ------------------------------------------------------------------------------ sidebar
st.sidebar.title("Filters")
top_n = st.sidebar.slider("Top N coins (overview)", 5, 50, 15, step=5)

coin_options = latest["coin_id"].to_list()
default_coins = latest.head(5)["coin_id"].to_list()
selected = st.sidebar.multiselect("Coins (trends)", coin_options, default=default_coins)

min_d, max_d = df["extracted_at"].min(), df["extracted_at"].max()
date_range = st.sidebar.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
else: # the user has picked only one date so far
    start = end = date_range[0] if isinstance(date_range, tuple) else date_range

mask = (df["extracted_at"].dt.date >= start) & (df["extracted_at"].dt.date <= end)
filtered = df[mask]

st.sidebar.markdown("---")
st.sidebar.caption("Built by **Sruthi Gudelli** · [GitHub repo](https://github.com/Sruthi-Gudelli/lsa-crypto-pipeline)")


# --------------------------------------------------------------------------------------- Header + KPIs
st.title("📈 Cryptocurrency Market Analytics")
hours_old = (pd.Timestamp.now(tz="UTC") - latest_ts).total_seconds() / 3600
if hours_old > 6:
    freshness_colour = "red"
    status = "🔴"
else:
    freshness_colour = "green"
    status = "🟢"
st.markdown(
    f"""
    <p style="color:{freshness_colour};">
        {status} Last updated {hours_old:.1f} hours ago
    </p>
    """
    ,
    unsafe_allow_html=True
)
st.caption(
    f"Source: CoinGecko API · refreshed by GitHub Actions · last snapshot "
    f"{latest_ts:%Y-%m-%d %H:%M} UTC  · "
    "**For education only. Not financial advice.**"
)

total_mcap = latest["market_cap_usd"].sum()
btc = latest.loc[latest["coin_id"] == "bitcoin", "market_cap_usd"]
btc_dom = (btc.iloc[0] / total_mcap * 100) if not btc.empty and total_mcap else float("nan")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total market cap (top 100)", f"${human(total_mcap)}")
k2.metric("24h volume", f"${human(latest['volume_24h_usd'].sum())}")
k3.metric("BTC dominance", f"{btc_dom:.1f}%")
k4.metric("Snapshots collected", f"{df['extracted_at'].nunique():,}")

# -------------------------------------------------------------------------------- tabs
tab_overview, tab_trends, tab_movers, tab_vol, tab_coins, tab_rank_change, tab_data, tab_insights = st.tabs(
    ["Market overview", "Price trends", "Movers", "Volatility", "Coin detail view", "Rank change table", "Data", "Insights"]
)

with tab_overview:
    top = latest.head(top_n)
    c1, c2 = st.columns(2)
    fig = px.bar(top, x = "symbol", y = "market_cap_usd", title = f"Top {top_n} by market cap",
                 labels={"market_cap_usd": "Market cap (USD)", "symbol": ""})
    c1.plotly_chart(fig, width="stretch")
    fig = px.treemap(top, path=["symbol"], values="market_cap_usd", title="Market cap share")
    c2.plotly_chart(fig, width="stretch")
    trend = filtered.groupby("extracted_at", as_index = False)["market_cap_usd"].sum()
    fig = px.line(trend, x="extracted_at", y = "market_cap_usd", markers=True, 
                  title="Total market cap over time",
                  labels={"extracted_at": "Snapshot (UTC)", "market_cap_usd": "USD"})
    st.plotly_chart(fig, width="stretch")

with tab_trends:
    if not selected:
        st.info("Select at least one coin in the sidebar.")
    else:
        sub = filtered[filtered["coin_id"].isin(selected)].copy()
        normalise = st.toggle("Normalise to 100 at start (compare % performance)", value=True)
        y = "price_usd"
        if normalise:
            sub["indexed"] = sub["price_usd"] / sub.groupby("coin_id")["price_usd"].transform("first") * 100
            y = "indexed"
        fig = px.line(sub, x="extracted_at", y=y, color="symbol", markers=True,
                      title="Indexed price (start = 100)" if normalise else "Price (USD)",
                      labels={"extracted_at": "Snapshot (UTC)", y: "Index" if normalise else "USD"})
        st.plotly_chart(fig, width="stretch")

with tab_movers:
    c1, c2 = st.columns(2)
    gainers = latest.nlargest(10, "pct_change_24h")
    losers = latest.nsmallest(10, "pct_change_24h")
    c1.plotly_chart(px.bar(gainers, x="pct_change_24h", y="symbol", orientation="h",
                           title="Top 10 gainers (24h %)", color_discrete_sequence=["#2e7d32"],
                           labels={"pct_change_24h": "% change", "symbol": ""}),
                    width="stretch")
    c2.plotly_chart(px.bar(losers, x="pct_change_24h", y="symbol", orientation="h",
                           title="Top 10 losers (24h %)", color_discrete_sequence=["#c62828"],
                           labels={"pct_change_24h": "% change", "symbol": ""}),
                    width="stretch")

with tab_vol:
    vol = (filtered.groupby("symbol", as_index=False)
           .agg(avg_range=("price_range_24h_pct", "mean"),
                avg_turnover=("volume_to_mcap", "mean"),
                mcap=("market_cap_usd", "last"))
           .dropna())
    fig = px.scatter(vol, x="avg_range", y="avg_turnover", size="mcap", hover_name="symbol",
                     log_y=True, title="Volatility vs turnover (bubble = market cap)",
                     labels={"avg_range": "Avg 24h high-low range (%)",
                             "avg_turnover": "Volume / market cap (log)"})
    st.plotly_chart(fig, width="stretch")


with tab_coins:
    coin = st.selectbox("Select a coin for its detailed view", coin_options)
    latest_df = df[df["extracted_at"] == latest_ts]
    coin_name = latest_df.loc[latest_df["coin_id"] == coin, "name"].iloc[0]
    coin_symbol = latest_df.loc[latest_df["coin_id"] == coin, "symbol"].iloc[0]
    st.title(f"{coin_name}({coin_symbol})")
    col1, col2 = st.columns(2)
    coin_price_change_pct = latest_df.loc[latest_df["coin_id"] == coin, "price_range_24h_pct"].iloc[0]
    col1.metric("Latest Price", 
                f"${latest_df.loc[latest_df["coin_id"] == coin, "price_usd"].iloc[0]:,.2f}")
    col1.metric("Market Capitalisation",
                 f"${human(latest_df.loc[latest_df["coin_id"] == coin, "market_cap_usd"].iloc[0])}")
    col1.metric("Market Cap Rank", 
                f"#{latest_df.loc[latest_df["coin_id"] == coin, "market_cap_rank"].iloc[0]}")
    col2.metric("24h Price Change", 
                f"+{coin_price_change_pct:,.2f}%" if coin_price_change_pct > 0 
                else f"-{abs(coin_price_change_pct):,.2f}%")
    col2.metric("24h Trading Volume", 
                f"${human(latest_df.loc[latest_df["coin_id"] == coin, "volume_24h_usd"].iloc[0])}")
    col2.metric("Volume/Market Cap",
                f"{latest_df.loc[latest_df["coin_id"] == coin, "volume_to_mcap"].iloc[0]:,.4f}")

    coin_df = df[df["coin_id"] == coin]
    fig = px.line(coin_df, x="extracted_at", y = "market_cap_rank", markers=True, 
                      title="Rank over time",
                      labels={"extracted_at": "Snapshot (UTC)", "market_cap_rank": "Rank"})
    st.plotly_chart(fig, width="stretch")
    


with tab_rank_change:
    st.title("Crypto currencies market cap rank moves")
    st.text("""
    Coins with their total rank moves between the observation window: 
    (+)value indicates ranks moved up 
    (-)value indicates ranks moved down
    """)
    filtered_df = filtered.sort_values("extracted_at")
    rank_summary = filtered_df.groupby(["coin_id", "symbol"])["market_cap_rank"].agg(
        first_rank = "first",
        last_rank = "last"
    )
    rank_summary["ranks_moved"] = rank_summary["first_rank"] - rank_summary["last_rank"]
    rank_summary = rank_summary.sort_values("ranks_moved", ascending=False)
    st.dataframe(rank_summary, width="stretch")


with tab_data:
    st.dataframe(filtered, width="stretch", hide_index=True)
    st.download_button("⬇️ Download filtered data (CSV)", filtered.to_csv(index=False),
                       file_name="crypto_prices_filtered.csv", mime="text/csv")
    st.download_button("⬇️ Download filtered data (JSON)", filtered.to_json(orient="records", indent=4),
                           file_name="crypto_prices_filtered.json", mime="application/json")

with tab_insights:
    #Insight-1
    first_snapshot = filtered["extracted_at"].min()
    last_snapshot = filtered["extracted_at"].max()
    first_df = filtered[filtered["extracted_at"] == first_snapshot]
    last_df = filtered[filtered["extracted_at"] == last_snapshot]
    total_mcap_first = first_df["market_cap_usd"].sum()
    total_mcap_last = last_df["market_cap_usd"].sum()
    if total_mcap_first > total_mcap_last:
        result = "DOWNWARD"
    else:
        result = "UPWARD"

    #Insight-2
    average_ratio = (filtered.groupby("name")["volume_to_mcap"].mean().sort_values(ascending = False))
    highest_ratio = round(average_ratio.iloc[0], 2)
    coin_with_highest_ratio = average_ratio.index[0]
    second_highest_ratio = round(average_ratio.iloc[1], 2)
    coin_with_second_highest_ratio = average_ratio.index[1]

    #Insight-3
    volatility = (filtered.groupby("name")["price_range_24h_pct"].mean().sort_values(ascending=False))
    coin_with_high_volatility = volatility.index[0]
    high_volatility = round(volatility.iloc[0], 2)

    #Insight-4
    filtered_df = filtered.sort_values("extracted_at")
    price_summary = filtered_df.groupby("name")["price_usd"].agg(
        first_price = "first",
        last_price = "last"
    )

    price_summary["pct_change"] = round(((price_summary["last_price"] - price_summary["first_price"]) / 
                                   price_summary["first_price"]) * 100, 2)

    price_summary = price_summary.sort_values("pct_change", ascending=False)
    highest_increase_coin = price_summary.index[0]
    highest_pct_increse = price_summary.iloc[0]["pct_change"]

    last_row = price_summary.shape[0]-1
    highest_decrease_coin = price_summary.index[last_row]
    highest_pct_decrease = abs(price_summary.iloc[last_row]["pct_change"])
    


    st.markdown(f"""
    # Cryptocurrency Market Data – Key Insights

## 1. Overall Cryptocurrency Market Capitalisation Trend

**Question:** Does total market capitalisation trend up or down across the observation window?

**Method:**
- Used `GROUP BY extracted_at` to calculate the total market capitalisation for each snapshot.
- Compared the first and last snapshots.

**Finding:**

Total market capitalisation fluctuated throughout the observation window, with periods of both increases and decreases. The overall movement was **{result}**.

**So what?**

This highlights how the overall market value of the cryptocurrencies in the dataset changed over the observation period. The fluctuations demonstrate that cryptocurrency market capitalisation can change over relatively short periods.

## 2. Trading Activity Relative to Market Capitalisation

**Question:** Which cryptocurrencies trade the most relative to their market size, and what could this indicate?

**Method:**
- Used the `volume_to_mcap` metric to measure trading volume relative to market capitalisation.
- Grouped the data by cryptocurrency.
- Calculated the average ratio across all observations.
- Ranked cryptocurrencies in descending order.

**Finding:**

**{coin_with_highest_ratio}** recorded the highest average volume-to-market-cap ratio of **{highest_ratio}**, followed by **{coin_with_second_highest_ratio}** at **{second_highest_ratio}**.

**So what?**

A higher ratio indicates greater trading activity relative to a cryptocurrency's market capitalisation. This could suggest stronger trading interest, increased speculation or higher market activity. However, a higher ratio does not necessarily indicate better liquidity or a safer investment.

## 3. Cryptocurrency Price Volatility

**Question:** Which cryptocurrencies experience the highest average 24-hour price ranges?

**Method:**
- Used the `price_range_24h_pct` metric to examine the difference between 24-hour high and low prices relative to the low price.
- Grouped observations by cryptocurrency.
- Calculated the average 24-hour price range for each coin.
- Sorted the results to identify cryptocurrencies with the highest average price ranges.

**Finding:**

**{coin_with_high_volatility}** recorded the highest average 24-hour price range of **{high_volatility}%**, indicating larger intraday price movements compared with the other cryptocurrencies analysed.

**So what?**

Larger price ranges indicate greater intraday price fluctuations. This helps identify cryptocurrencies that experience more pronounced price movements. However, price range is a proxy for volatility rather than a complete statistical measure of it.

## 4. Price Performance Across the Observation Window

**Question:** Which cryptocurrencies experienced the largest price increases or decreases across the observation window?

**Method:**
- Identified the first and last recorded prices for each cryptocurrency.
- Calculated the percentage change between the first and last observations.
- Ranked cryptocurrencies based on their percentage price changes.

**Finding:**

**{highest_increase_coin}** recorded the highest price increase of **{highest_pct_increse}%**, while **{highest_decrease_coin}** experienced the largest decrease of **{highest_pct_decrease}%** during the observation window.

**So what?**

This comparison highlights differences in cryptocurrency price performance over the observation period. It helps identify the largest price movements within the dataset, although past movements do not predict future performance.

---

**Overall conclusion**

The analysis demonstrates how cryptocurrency market capitalisation, trading activity, price ranges and price performance changed across the observation window. Python and Pandas were used to transform raw market data into meaningful insights, supporting data-driven exploration and visualisation.

*Disclaimer: This analysis is for educational purposes only and is not financial advice.*
""")