import pandas as pd
import numpy as np

def clean_movies_csv(input_file='movies.csv', output_file='movies_clean.csv'):
    """
    Clean the movies CSV file by:
    1. Removing empty columns
    2. Handling missing values
    3. Ensuring proper data types
    4. Removing duplicate rows
    """
    
    try:
        # Read the CSV file
        print(f"Reading {input_file}...")
        df = pd.read_csv(input_file)
        
        print(f"Original shape: {df.shape}")
        print(f"Original columns: {list(df.columns)}")
        
        # Remove completely empty columns
        empty_cols = [col for col in df.columns if df[col].isna().all()]
        if empty_cols:
            print(f"Removing empty columns: {empty_cols}")
            df = df.drop(columns=empty_cols)
        
        # Remove columns that are mostly empty
        mostly_empty_cols = []
        for col in df.columns:
            if df[col].isna().sum() / len(df) > 0.9:
                mostly_empty_cols.append(col)
        
        if mostly_empty_cols:
            print(f"Removing mostly empty columns: {mostly_empty_cols}")
            df = df.drop(columns=mostly_empty_cols)
        
        # Removing columns with only empty strings or whitespace
        whitespace_cols = []
        for col in df.columns:
            if df[col].dtype == 'object':  # String columns
                if df[col].str.strip().eq('').all() or df[col].isna().all():
                    whitespace_cols.append(col)
        
        if whitespace_cols:
            print(f"Removing whitespace-only columns: {whitespace_cols}")
            df = df.drop(columns=whitespace_cols)
        
        # Cleaning up the data in each column
        print("Cleaning data in columns...")
        
        # Clean numeric columns
        numeric_columns = ['year', 'score', 'votes', 'budget', 'gross', 'runtime']
        
        for col in numeric_columns:
            if col in df.columns:
                # Convert to string first, then remove non-numeric characters except decimal points
                df[col] = df[col].astype(str).str.replace(r'[^\d.]', '', regex=True)
                # Replace empty strings with NaN
                df[col] = df[col].replace('', np.nan)
                # Convert to numeric
                df[col] = pd.to_numeric(df[col], errors='coerce')
                print(f"Converted {col} to numeric")
        
        # Clean text columns (strip whitespace)
        text_columns = ['name', 'rating', 'genre', 'released', 'director', 'writer', 'star', 'country', 'company']
        
        for col in text_columns:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()
                # Replacing 'nan' strings with actual NaN
                df[col] = df[col].replace('nan', np.nan)
        
        # Remove duplicate rows
        initial_rows = len(df)
        df = df.drop_duplicates()
        duplicates_removed = initial_rows - len(df)
        if duplicates_removed > 0:
            print(f"Removed {duplicates_removed} duplicate rows")
        
        # Remove rows with important missing data
        critical_columns = ['year', 'genre', 'gross']
        rows_before = len(df)
        df = df.dropna(subset=critical_columns)
        rows_after = len(df)
        rows_removed = rows_before - rows_after
        if rows_removed > 0:
            print(f"Removed {rows_removed} rows with missing critical data (year, genre, gross)")
        
        # Fill other missing numeric values with 0
        for col in numeric_columns:
            if col in df.columns:
                df[col] = df[col].fillna(0)
        
        # Ensure year is integer
        if 'year' in df.columns:
            df['year'] = df['year'].astype(int)
        
        print(f"Final shape: {df.shape}")
        print(f"Final columns: {list(df.columns)}")
        print(f"Data types:\n{df.dtypes}")
        
        # Save cleaned CSV
        df.to_csv(output_file, index=False)
        print(f"Cleaned data saved to {output_file}")
        
        # Print some statistics
        print("\nData Summary:")
        print(f"Total movies: {len(df)}")
        print(f"Years range: {df['year'].min()} - {df['year'].max()}")
        print(f"Unique genres: {df['genre'].nunique()}")
        print(f"Total gross revenue: ${df['gross'].sum():,.0f}")
        
        return df
        
    except Exception as e:
        print(f"Error cleaning CSV: {e}")
        return None

def validate_data(df):
    """Validate the cleaned data for common issues"""
    print("\nData Validation:")
    
    # Check for missing values
    missing_data = df.isnull().sum()
    if missing_data.any():
        print("Missing values per column:")
        for col, count in missing_data[missing_data > 0].items():
            print(f"  {col}: {count} missing")
    else:
        print("No missing values")
    
    # Check data ranges
    if 'year' in df.columns:
        print(f"Year range: {df['year'].min()} - {df['year'].max()}")
    
    if 'gross' in df.columns:
        print(f"Gross revenue range: ${df['gross'].min():,.0f} - ${df['gross'].max():,.0f}")
    
    # Check for zero or negative values in numeric fields
    numeric_cols = ['gross', 'budget', 'votes', 'score']
    for col in numeric_cols:
        if col in df.columns:
            zeros = (df[col] <= 0).sum()
            if zeros > 0:
                print(f"{col}: {zeros} zero/negative values")

# Run the cleaning process
if __name__ == "__main__":
    # Clean the CSV file
    cleaned_df = clean_movies_csv('movies.csv', 'movies_clean.csv')
    
    if cleaned_df is not None:
        # Validate the cleaned data
        validate_data(cleaned_df)
        