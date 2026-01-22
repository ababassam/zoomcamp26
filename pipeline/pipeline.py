import sys
import pandas as pd

print("arguments", sys.argv)

day = int(sys.argv[1])
print(f"Running pipeline for day {day}")

month = int(sys.argv[1])

df = pd.DataFrame({"day": [1, 2], "passanger": [3, 4]})
df['month'] = month
print(df.head())

df.to_parquet(f"output_day_{sys.argv[1]}.parquet")