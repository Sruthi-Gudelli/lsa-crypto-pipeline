import json, glob
import pandas as pd

files = sorted(glob.glob('data/raw/*.json'))
frames = []

for f in files:
    payload = json.load(open(f, encoding = 'utf-8'))
    df = pd.DataFrame(payload['data'])
    df['extracted_at'] = payload['extracted_at']
    frames.append(df)
raw = pd.concat(frames, ignore_index=True)
raw['last_updated'] = pd.to_datetime(raw['last_updated'])

print("Shape of the dataset (rows, columns):\n ", raw.shape)
print("\nData type of each column:\n", raw.dtypes)
print("\nDisplaying null counts per column:\n", raw.isna().sum().sort_values(ascending = False))
print("\nTotal records for each cryptocurrency:\n", raw['id'].value_counts().head())
