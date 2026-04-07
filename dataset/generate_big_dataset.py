import pandas as pd

MULTIPLIER = 20   

df = pd.read_csv("spotify.csv")

big_df = pd.concat([df] * MULTIPLIER, ignore_index=True)
big_df.to_csv("spotify_big.csv", index=False)

print(f"Created dataset with {len(big_df)} rows")