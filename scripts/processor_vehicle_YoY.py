import pandas as pd

def load_and_clean_data(filepath="data/vahan_master_summary.csv"):
    df = pd.read_csv(filepath)

    # Strip spaces in headers
    df.columns = [col.strip() for col in df.columns]

    # Ensure correct data types
    df["Year"] = df["Year"].astype(str)
    numeric_cols = ["4WIC", "LMV", "MMV", "HMV", "TOTAL", "2WIC", "2WN", "2WT", "3WN", "3WT"]

    for col in numeric_cols:
        # Remove commas and convert to integer
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

    return df

def split_and_save(df):
    # ---- TWO WHEELER ----
    two_wheeler = df[["Year", "2WIC", "2WN", "2WT"]].copy()
    two_wheeler["TOTAL"] = two_wheeler[["2WIC", "2WN", "2WT"]].sum(axis=1)
    # Remove rows where all numeric columns = 0
    two_wheeler = two_wheeler[["Year", "2WIC", "2WT", "2WN", "TOTAL"]]
    two_wheeler = two_wheeler[(two_wheeler.iloc[:, 1:] != 0).any(axis=1)]
    two_wheeler.to_csv("data/two_wheeler_summary.csv", index=False)

    # ---- THREE WHEELER ----
    three_wheeler = df[["Year", "3WN", "3WT"]].copy()
    three_wheeler["TOTAL"] = three_wheeler[["3WN", "3WT"]].sum(axis=1)
    three_wheeler = three_wheeler[(three_wheeler.iloc[:, 1:] != 0).any(axis=1)]
    three_wheeler.to_csv("data/three_wheeler_summary.csv", index=False)

    # ---- FOUR WHEELER ----
    four_wheeler = df[["Year", "4WIC", "LMV", "MMV", "HMV"]].copy()
    four_wheeler["TOTAL"] = four_wheeler[["4WIC", "LMV", "MMV", "HMV"]].sum(axis=1)
    four_wheeler = four_wheeler[(four_wheeler.iloc[:, 1:] != 0).any(axis=1)]
    four_wheeler.to_csv("data/four_wheeler_summary.csv", index=False)

    print("✅ Clean integer-based CSVs created without zero-only rows.")

if __name__ == "__main__":
    df = load_and_clean_data()
    split_and_save(df)
# import pandas as pd

# # Input and output file paths
# input_file = "data_QoQ/vahan_monthly_summary.csv"   # Replace with your file name
# output_file = "quarterly_vehicle_summary.csv"

# # Read the raw CSV
# df = pd.read_csv(input_file)

# # Drop unused columns: VEHICLE CLASS and UNUSED
# df = df.drop(columns=["VEHICLE CLASS", "UNUSED"], errors='ignore')

# # Define mapping for quarters
# quarter_map = {
#     'JAN': 'Q1', 'FEB': 'Q1', 'MAR': 'Q1',
#     'APR': 'Q2', 'MAY': 'Q2', 'JUN': 'Q2',
#     'JUL': 'Q3', 'AUG': 'Q3', 'SEP': 'Q3',
#     'OCT': 'Q4', 'NOV': 'Q4', 'DEC': 'Q4'
# }
# df['quarter'] = df['MONTH'].map(quarter_map)

# # Group by Year and Quarter
# grouped = df.groupby(['YEAR', 'quarter']).sum(numeric_only=True).reset_index()

# # Prepare the new DataFrame
# output = pd.DataFrame()
# output['year'] = grouped['YEAR']
# output['quarter'] = grouped['quarter']

# # 2W calculations
# output['2WIC'] = grouped['2WIC']
# output['2WN'] = grouped['2WN']
# output['2WT'] = grouped['2WT']
# output['total_2w'] = grouped['2WIC'] + grouped['2WN'] + grouped['2WT']

# # 3W calculations
# output['3WIC'] = grouped['3WIC']
# output['3WN'] = grouped['3WN']
# output['3WT'] = grouped['3WT']
# output['total_3w'] = grouped['3WIC'] + grouped['3WN'] + grouped['3WT']

# # 4W calculations
# output['4WIC'] = grouped['4WIC']
# output['LMV'] = grouped['LMV']
# output['MMV'] = grouped['MMV']
# output['HM'] = grouped['HMV']  # Taking HMV as HM
# output['TOTAL_4W'] = grouped['4WIC'] + grouped['LMV'] + grouped['MMV'] + grouped['HMV']

# # TOTAL
# output['TOTAL'] = grouped['TOTAL']

# # Save to CSV
# output.to_csv(output_file, index=False)

# print(f"Quarterly summary saved to {output_file}")
