from flask import Flask, request
import logging
from google.auth import default
from google.auth.transport.requests import AuthorizedSession

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

PROJECT_ID = "estudo-etl-481613"
LOCATION = "us-central1"
REPOSITORY = "dataform-estudo-etl"
BRANCH = "main"

@app.route("/", methods=["POST"])
def run_dataform():
    try:
        event = request.get_json(silent=True)
        logging.info("Evento recebido do Eventarc")

        credentials, _ = default(
            scopes=["https://www.googleapis.com/auth/cloud-platform"]
        )
        session = AuthorizedSession(credentials)

        # 1️⃣ Compilar o repositório
        compile_url = (
            f"https://dataform.googleapis.com/v1beta1/"
            f"projects/{PROJECT_ID}/locations/{LOCATION}/"
            f"repositories/{REPOSITORY}/compilationResults"
        )

        compile_resp = session.post(
            compile_url,
            json={"gitCommitish": BRANCH}
        )

        if compile_resp.status_code >= 300:
            logging.error(f"Erro na compilação: {compile_resp.text}")
            return "Erro Dataform", 200

        compilation_result = compile_resp.json()["name"]
        logging.info(f"CompilationResult criado: {compilation_result}")

        # 2️⃣ Executar DAG (mart + dependências)
        invoke_url = (
            f"https://dataform.googleapis.com/v1beta1/"
            f"projects/{PROJECT_ID}/locations/{LOCATION}/"
            f"repositories/{REPOSITORY}/workflowInvocations"
        )

        invoke_body = {
            "compilationResult": compilation_result,
            "invocationConfig": {
                "includedTags": ["mart"],
                "transitiveDependenciesIncluded": True
            }
        }

        invoke_resp = session.post(invoke_url, json=invoke_body)

        if invoke_resp.status_code >= 300:
            logging.error(f"Erro ao executar Dataform: {invoke_resp.text}")
        else:
            logging.info("Dataform executado com sucesso (stage → mart)")

    except Exception:
        logging.exception("Erro inesperado no Dataform Runner")

    # Eventarc exige 200
    return "Evento processado", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
