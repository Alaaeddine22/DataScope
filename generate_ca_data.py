import pandas as pd
import numpy as np
import os

def generate_ca_contingency():
    source_path = 'docs/Railway_Station_Dataset.xlsx'
    output_path = 'docs/Railway_CA_Dataset.xlsx'

    if not os.path.exists(source_path):
        print(f"Error: {source_path} not found.")
        return

    # Load data
    df_raw = pd.read_excel(source_path)
    
    # Take exactly 8 stations
    df = df_raw.head(8).copy()
    
    # Select numeric features
    features = ['Passengers/day', 'Platforms', 'Trains/day', 'Surface_(m²)', 
                'Consumption_(kWh)', 'Noise_(dB)', 'Temperature_(°C)', 'Safety_(%)']
    df = df[features]
    
    # Scale features to 1-10 range for a "Profile" matrix suitable for AFC
    for col in features:
        col_min = df[col].min()
        col_max = df[col].max()
        if col_max > col_min:
            df[col] = (((df[col] - col_min) / (col_max - col_min)) * 9 + 1).round().astype(int)
        else:
            df[col] = 5 # Default middle value

    # Rename index to Station_N
    df.index = [f"Station_{i+1}" for i in range(len(df))]

    # Save to Excel
    df.to_excel(output_path)
    
    print(f"Success: Professional CA Profile Dataset generated at {output_path}")
    print("\nPreview of the Profile Matrix (8 rows):")
    print(df)

if __name__ == "__main__":
    generate_ca_contingency()
