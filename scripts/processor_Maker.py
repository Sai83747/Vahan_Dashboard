import pandas as pd

def process_quarterly(input_csv, output_csv):
    # Read CSV safely
    df = pd.read_csv(
        input_csv,
        dtype=str,
        quotechar='"',
        on_bad_lines='skip'
    )

    # Normalize maker names
    df['Maker'] = df['Maker'].astype(str).str.strip().str.upper()

    # Ensure numeric conversion for monthly values (JAN → TOTAL)
    for col in df.columns[3:]:
        df[col] = (
            pd.to_numeric(df[col].replace(',', '', regex=True), errors='coerce')
            .fillna(0)
            .astype(int)
        )

    # Quarterly sums
    df['Q1'] = df[['JAN','FEB','MAR']].sum(axis=1)
    df['Q2'] = df[['APR','MAY','JUN']].sum(axis=1)
    df['Q3'] = df[['JUL','AUG','SEP']].sum(axis=1)
    df['Q4'] = df[['OCT','NOV','DEC']].sum(axis=1)
    df['Year_TOTAL'] = df[['Q1','Q2','Q3','Q4']].sum(axis=1)

    # Keep only useful columns (ignore Maker_id for grouping)
    df = df[['Year','Maker','Q1','Q2','Q3','Q4','Year_TOTAL']]

    # Aggregate by Maker + Year
    df = df.groupby(['Maker','Year'], as_index=False).sum()

    # Pivot so each year becomes separate set of columns
    pivot = df.pivot_table(
        index='Maker',
        columns='Year',
        values=['Q1','Q2','Q3','Q4','Year_TOTAL'],
        aggfunc='sum',
        fill_value=0
    )

    # Flatten column names → e.g., "2019_Q1"
    pivot.columns = [f"{year}_{col}" for col, year in pivot.columns]
    pivot = pivot.reset_index()

    # Save output
    pivot.to_csv(output_csv, index=False)
    print(f"Processed file saved → {output_csv}")


if __name__ == "__main__":
    input_file = "maker_copy.csv"
    output_file = "output2.csv"
    process_quarterly(input_file, output_file)