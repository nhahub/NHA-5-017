from db_connection import read_data

df = read_data("""
    SELECT TOP 5
        ASIN,
        Title,
        Price,
        OldPrice,
        DiscountPct
    FROM PriceSnapshots
""")

print(df)