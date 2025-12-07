# This method maps merhcants to categories  using pandas Merge functionality, unmapped categories default to UNKNOWN
def normalize_categories(transactions_df, categories_df):

    merged = transactions_df.merge(
        categories_df,
        left_on="merchant_normalized",
        right_on="merchant",
        how="left"
    )

    merged = merged.drop(columns=["merchant_y"])
    merged["merchant_category"] = merged["merchant_category"].fillna("UNKNOWN")

    # Returns left joined dataframe 
    return merged
