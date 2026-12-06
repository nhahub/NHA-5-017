
import pyodbc
import pandas as pd


def get_connection():

    connection_string = (
        "Driver={ODBC Driver 17 for SQL Server};"
        "Server=.\\MSSQL2025;"
        "Database=AmazonEgPrices;"
        "Trusted_Connection=yes;"
    )

    return pyodbc.connect(connection_string)


def read_data(query, params=None):

    connection = get_connection()

    try:
        df = pd.read_sql_query(
            query,
            connection,
            params=params
        )

        return df

    finally:
        connection.close()
