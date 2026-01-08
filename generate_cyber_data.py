import pandas as pd
import numpy as np

def generate_english_cyber_dataset():
    source_path = 'docs/Railway_Station_Dataset.xlsx'
    target_path = 'docs/TP5_Cyber_Dataset_EN.xlsx'
    
    # Load source data
    df = pd.read_excel(source_path)
    
    # Take first 100 rows
    df = df.head(100).copy()
    
    # Define mapping to English Cybersecurity indicators
    # We want consistent scales for a realistic security scan
    
    # 1. Suspect Attempts: Higher when Safety is lower
    # Safety is usually a %, so 100 - Safety provides a risk-based metric
    df['Suspect Attempts'] = (100 - df['Safety_(%)']).astype(int)
    
    # 2. Connection Speed (Mbps): Based on Consumption
    # Map Consumption to a range like 10-1000 Mbps
    min_cons = df['Consumption_(kWh)'].min()
    max_cons = df['Consumption_(kWh)'].max()
    df['Connection Speed (Mbps)'] = (10 + (df['Consumption_(kWh)'] - min_cons) / (max_cons - min_cons) * 990).round(1)
    
    # 3. Vulnerability Score: Based on Surface area (indicator of network size/complexity)
    # Scale Surface to 0-10 score
    min_surf = df['Surface_(m²)'].min()
    max_surf = df['Surface_(m²)'].max()
    df['Vulnerability Score'] = (df['Surface_(m²)'] - min_surf) / (max_surf - min_surf) * 10
    
    # 4. Connected Devices: Based on Passengers/day
    # Scale Passengers to a range like 5-100 devices
    min_pass = df['Passengers/day'].min()
    max_pass = df['Passengers/day'].max()
    df['Connected Devices'] = (5 + (df['Passengers/day'] - min_pass) / (max_pass - min_pass) * 95).astype(int)
    
    # Select only the generated columns
    cyber_df = df[['Suspect Attempts', 'Connection Speed (Mbps)', 'Vulnerability Score', 'Connected Devices']]
    
    # Save to Excel
    cyber_df.to_excel(target_path, index=False)
    print(f"Dataset generated successfully at: {target_path}")
    print(cyber_df.head())

if __name__ == "__main__":
    generate_english_cyber_dataset()
