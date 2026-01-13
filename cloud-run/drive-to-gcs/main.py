from flask import Flask
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from google.cloud import storage
import pandas as pd
import io
import os
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

BUCKET_NAME = "estudo_etl"

# 📌 CONFIGURAÇÃO DAS BASES
FILES = [
    {
        "name": "campanhas_crm",
        "file_id": "1H49Jna4GV1bNtx-vnEWV1etbi6uaIyVs",
        "destination_path": "raw/tabelas/campanhas_crm.csv"
    },
    {
        "name": "resultados_ads",
        "file_id": "1Fdxz0s2Uhsz_9Pqsya_MxWGfl2RiFI6K",
        "destination_path": "raw/tabelas/resultados_ads.csv"
    }
]

@app.route("/", methods=["POST"])
def run_pipeline():
    drive_service = build("drive", "v3")
    storage_client = storage.Client()
    bucket = storage_client.bucket(BUCKET_NAME)

    for file_cfg in FILES:
        try:
            logging.info(f"Processando arquivo: {file_cfg['name']}")

            request_file = drive_service.files().get_media(
                fileId=file_cfg["file_id"]
            )

            file_bytes = io.BytesIO()
            downloader = MediaIoBaseDownload(file_bytes, request_file)

            done = False
            while not done:
                _, done = downloader.next_chunk()

            file_bytes.seek(0)

            # Lê XLSX → CSV
            df = pd.read_excel(file_bytes)
            csv_data = df.to_csv(index=False)

            blob = bucket.blob(file_cfg["destination_path"])
            blob.upload_from_string(csv_data, content_type="text/csv")

            logging.info(
                f"Arquivo {file_cfg['name']} enviado para "
                f"gs://{BUCKET_NAME}/{file_cfg['destination_path']}"
            )

        except Exception as e:
            logging.exception(
                f"Erro ao processar arquivo {file_cfg['name']}"
            )
            # ⚠️ Não quebra o pipeline inteiro
            continue

    return "Arquivos processados com sucesso", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
