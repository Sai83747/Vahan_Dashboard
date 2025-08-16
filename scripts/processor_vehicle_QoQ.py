import pandas as pd

# Input and output file paths
input_file = "vahan_monthly_summary.csv"   # Replace with your file name
output_file = "quarterly_vehicle_summary2.csv"

# Read the raw CSV
df = pd.read_csv(input_file)

# Drop unused columns: VEHICLE CLASS and UNUSED
df = df.drop(columns=["VEHICLE CLASS", "UNUSED"], errors='ignore')

# Define mapping for quarters
quarter_map = {
    'JAN': 'Q1', 'FEB': 'Q1', 'MAR': 'Q1',
    'APR': 'Q2', 'MAY': 'Q2', 'JUN': 'Q2',
    'JUL': 'Q3', 'AUG': 'Q3', 'SEP': 'Q3',
    'OCT': 'Q4', 'NOV': 'Q4', 'DEC': 'Q4'
}
df['quarter'] = df['MONTH'].map(quarter_map)

# Group by Year and Quarter
grouped = df.groupby(['YEAR', 'quarter']).sum(numeric_only=True).reset_index()

# Prepare the new DataFrame
output = pd.DataFrame()
output['year'] = grouped['YEAR']
output['quarter'] = grouped['quarter']

# 2W calculations
output['2WIC'] = grouped['2WIC']
output['2WN'] = grouped['2WN']
output['2WT'] = grouped['2WT']
output['total_2w'] = grouped['2WIC'] + grouped['2WN'] + grouped['2WT']

# 3W calculations
output['3WIC'] = grouped['3WIC']
output['3WN'] = grouped['3WN']
output['3WT'] = grouped['3WT']
output['total_3w'] = grouped['3WIC'] + grouped['3WN'] + grouped['3WT']

# 4W calculations
output['4WIC'] = grouped['4WIC']
output['LMV'] = grouped['LMV']
output['MMV'] = grouped['MMV']
output['HM'] = grouped['HMV']  # Taking HMV as HM
output['TOTAL_4W'] = grouped['4WIC'] + grouped['LMV'] + grouped['MMV'] + grouped['HMV']

# TOTAL
output['TOTAL'] = grouped['TOTAL']

# Save to CSV
output.to_csv(output_file, index=False)

print(f"Quarterly summary saved to {output_file}")
