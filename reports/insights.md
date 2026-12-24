# Cryptocurrency Market Data – Key Insights

## 1. Overall Cryptocurrency Market Capitalisation Trend

**Question:** Does total market capitalisation trend up or down across the observation window?

**Method:**
- Used SQL `GROUP BY extracted_at` to calculate the total market capitalisation for each snapshot.
- Compared the first and last snapshots.

**Finding:**

Total market capitalisation fluctuated throughout the observation window, with periods of both increases and decreases. The overall movement was DOWNWARD.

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

Ethena(ENA) recorded the highest average volume-to-market-cap ratio of 0.324, followed by Tether(USDT) at 0.285.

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

Provenance Blockchain(HASH) recorded the highest average 24-hour price range of 23.97%, indicating larger intraday price movements compared with the other cryptocurrencies analysed.

**So what?**

Larger price ranges indicate greater intraday price fluctuations. This helps identify cryptocurrencies that experience more pronounced price movements. However, price range is a proxy for volatility rather than a complete statistical measure of it.

## 4. Price Performance Across the Observation Window

**Question:** Which cryptocurrencies experienced the largest price increases or decreases across the observation window?

**Method:**
- Identified the first and last recorded prices for each cryptocurrency.
- Calculated the percentage change between the first and last observations.
- Ranked cryptocurrencies based on their percentage price changes.

**Finding:**

Lighter(LIT) recorded the highest price increase of 40.32%, while KuCoin Token(KCS) experienced the largest decrease of 36.44% during the observation window.

**So what?**

This comparison highlights differences in cryptocurrency price performance over the observation period. It helps identify the largest price movements within the dataset, although past movements do not predict future performance.

---

**Overall conclusion**

The analysis demonstrates how cryptocurrency market capitalisation, trading activity, price ranges and price performance changed across the observation window. SQL and Python were used to transform raw market data into meaningful insights, supporting data-driven exploration and visualisation.

*Disclaimer: This analysis is for educational purposes only and is not financial advice.*