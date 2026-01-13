from flask import Flask, request
from google.cloud import bigquery
import logging
import os

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

PROJECT_ID = "estudo-etl-481613"
DATASET_ID = "raw_marketing_performance"

# 📌 CONFIGURAÇÃO DAS TABELAS RAW
TABLES = [
    {
        "name": "raw_campanhas",
        "gcs_uri": "gs://estudo_etl/raw/tabelas/campanhas_crm.csv"
    },
    {
        "name": "raw_ads",
        "gcs_uri": "gs://estudo_etl/raw/tabelas/resultados_ads.csv"
    }
]

@app.route("/", methods=["POST"])
def load_raw_tables():
    client = bigquery.Client(project=PROJECT_ID)

    for table_cfg in TABLES:
        try:
            table_id = f"{PROJECT_ID}.{DATASET_ID}.{table_cfg['name']}"
            logging.info(f"Carregando {table_id} a partir de {table_cfg['gcs_uri']}")

            job_config = bigquery.LoadJobConfig(
                source_format=bigquery.SourceFormat.CSV,
                skip_leading_rows=1,
                autodetect=True,
                write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
            )

            load_job = client.load_table_from_uri(
                table_cfg["gcs_uri"],
                table_id,
                job_config=job_config,
            )

            load_job.result()
            logging.info(f"Tabela {table_id} carregada com sucesso")

        except Exception:
            logging.exception(f"Erro ao carregar {table_cfg['name']}")
            # não quebra o pipeline inteiro
            continue

    return "Carga RAW concluída", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
