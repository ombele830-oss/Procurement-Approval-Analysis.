import pandas as pd

def clean_data(data):

    # Remove duplicate records
    data = data.drop_duplicates()

    # Remove extra spaces from column names
    data.columns = data.columns.str.strip()

    # Clean text values
    for column in data.select_dtypes(include="object").columns:
        data[column] = data[column].str.strip()

    # Return cleaned data
    return data