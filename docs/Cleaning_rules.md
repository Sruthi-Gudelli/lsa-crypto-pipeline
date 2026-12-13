1. Keep only the columns in the data dictionary; rename to snake_case with units (price_usd).
2. symbol → upper case, trimmed. name → trimmed.
3. Convert numeric columns with pd.to_numeric(errors="coerce").
4. Parse timestamps as UTC datetimes.
5. Drop rows with no coin_id, price_usd or extracted_at. Drop prices ≤ 0.
6. De-duplicate on the natural key (coin_id, extracted_at).
7. Add derived fields: price_range_24h_pct, volume_to_mcap.
8. 
