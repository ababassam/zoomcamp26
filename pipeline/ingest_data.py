#!/usr/bin/env python
# coding: utf-8

import click
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm

dtype = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64"
}

parse_dates = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime"
]

@click.command()
@click.option("--pg-user", type=str, default="root", help="PostgreSQL user")
@click.option("--pg-pass", type=str, default="root", help="PostgreSQL password")
@click.option("--pg-host", type=str, default="localhost", help="PostgreSQL host")
@click.option("--pg-port", type=int, default=5432, help="PostgreSQL port")
@click.option("--pg-db", type=str, default="ny_taxi", help="PostgreSQL database")
@click.option("--year", type=int, default=2021, help="Year of data to ingest")
@click.option("--month", type=int, default=1, help="Month of data to ingest")
@click.option("--data-type", type=click.Choice(["yellow", "green"]), default="yellow", help="Type of taxi data (yellow or green)")
@click.option("--target-table", type=str, default=None, help="Target table name (auto-generated if not specified)")
@click.option("--chunksize", type=int, default=100000, help="Chunk size for reading CSV")
@click.option("--ingest-zones", is_flag=True, help="Also ingest taxi zone lookup table")
def run(pg_user, pg_pass, pg_host, pg_port, pg_db, year, month, data_type, target_table, chunksize, ingest_zones):
    # Set target table name if not specified
    if target_table is None:
        target_table = f"{data_type}_taxi_data"
    
    # Build URL based on data type
    if data_type == "yellow":
        prefix = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/'
        url = f"{prefix}/yellow_tripdata_{year}-{month:02d}.csv.gz"
    elif data_type == "green":
        prefix = 'd37ci6vzurychx.cloudfront.net/trip-data/'
        url = f"https://{prefix}green_tripdata_{year}-{month:02d}.parquet"
    
    engine = create_engine(f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')
    
    # Ingest taxi zone lookup if requested
    if ingest_zones:
        ingest_taxi_zones(engine)
    
    # Ingest main taxi data
    if data_type == "yellow":
        ingest_yellow_taxi(url, engine, target_table, chunksize)
    elif data_type == "green":
        ingest_green_taxi(url, engine, target_table, chunksize)


def ingest_yellow_taxi(url, engine, target_table, chunksize):
    """Ingest yellow taxi CSV data"""
    print(f"Ingesting yellow taxi data from {url}")
    df_iter = pd.read_csv(
        url,
        dtype=dtype,
        parse_dates=parse_dates,
        iterator=True,
        chunksize=chunksize,
    )
    
    first = True
    for df_chunk in tqdm(df_iter):
        if first:
            df_chunk.head(0).to_sql(
                name=target_table,
                con=engine,
                if_exists="replace"
            )
            first = False
            print(f"Table '{target_table}' created")
            
        df_chunk.to_sql(
            name=target_table,
            con=engine,
            if_exists="append"
        )
        print(f"Inserted: {len(df_chunk)} rows")


def ingest_green_taxi(url, engine, target_table, chunksize):
    """Ingest green taxi parquet data"""
    print(f"Ingesting green taxi data from {url}")
    df = pd.read_parquet(url)
    
    # Insert data in chunks
    for i in tqdm(range(0, len(df), chunksize)):
        df_chunk = df.iloc[i:i + chunksize]
        
        if i == 0:
            df_chunk.head(0).to_sql(
                name=target_table,
                con=engine,
                if_exists="replace"
            )
            print(f"Table '{target_table}' created")
        
        df_chunk.to_sql(
            name=target_table,
            con=engine,
            if_exists="append"
        )
        print(f"Inserted: {len(df_chunk)} rows")


def ingest_taxi_zones(engine):
    """Ingest taxi zone lookup table"""
    url = "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/misc/taxi_zone_lookup.csv"
    print(f"Ingesting taxi zone lookup from {url}")
    
    df_zones = pd.read_csv(url)
    df_zones.to_sql(
        name="taxi_zone_lookup",
        con=engine,
        if_exists="replace",
        index=False
    )
    print(f"Taxi zone lookup table created with {len(df_zones)} zones")
        
if __name__ == "__main__":
    run()