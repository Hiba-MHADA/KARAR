import dlt
import pandas as pd

@dlt.resource(name="raw_clients", write_disposition="replace")
def clients_source():
    df = pd.read_csv("ingestion/data_raw/clients.csv")
    yield df.to_dict(orient="records")

@dlt.resource(name="raw_credit_history", write_disposition="replace")
def credit_history_source():
    df = pd.read_csv("ingestion/data_raw/credit_history.csv")
    yield df.to_dict(orient="records")

def run_pipeline():
    pipeline = dlt.pipeline(
        pipeline_name="karar_credit_scoring",
        destination="duckdb",
        dataset_name="raw"
    )
    load_info = pipeline.run([clients_source(), credit_history_source()])
    print(load_info)

if __name__ == "__main__":
    run_pipeline()