import json
import os
import queue
import threading

from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

log_queue = queue.Queue()
transferring = threading.Event()

_drive_client = None
_blob_client = None
_lock = threading.Lock()


def _get_clients():
    global _drive_client, _blob_client
    if _drive_client is None:
        from azure_blob_client import AzureBlobClient
        from config import (
            AZURE_CONNECTION_STRING,
            AZURE_CONTAINER_NAME,
            GOOGLE_SERVICE_ACCOUNT_FILE,
        )
        from google_drive_client import GoogleDriveClient

        with _lock:
            if _drive_client is None:
                _drive_client = GoogleDriveClient(GOOGLE_SERVICE_ACCOUNT_FILE)
                _blob_client = AzureBlobClient(AZURE_CONNECTION_STRING, AZURE_CONTAINER_NAME)
                _blob_client.ensure_container_exists()
    return _drive_client, _blob_client


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/origem")
def api_origem():
    from config import GOOGLE_DRIVE_FOLDER_ID

    try:
        drive, _ = _get_clients()
        arquivos = drive.list_files(GOOGLE_DRIVE_FOLDER_ID)
        return jsonify(arquivos)
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


@app.route("/api/destino")
def api_destino():
    try:
        _, blob = _get_clients()
        blobs = blob.list_blobs()
        return jsonify(blobs)
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


@app.route("/api/transferir", methods=["POST"])
def api_transferir():
    if transferring.is_set():
        return jsonify({"erro": "Transferencia ja em andamento"}), 400

    t = threading.Thread(target=_executar_transferencia, daemon=True)
    t.start()
    return jsonify({"status": "iniciado"})
    

@app.route("/api/stream")
def api_stream():
    def stream():
        while True:
            try:
                msg = log_queue.get(timeout=30)
                yield f"data: {json.dumps(msg)}\n\n"
                if msg.get("tipo") == "fim":
                    break
            except queue.Empty:
                yield f"data: {json.dumps({'tipo': 'heartbeat'})}\n\n"

    return Response(stream(), mimetype="text/event-stream")


def _log(tipo, mensagem="", dados=None):
    log_queue.put({"tipo": tipo, "mensagem": mensagem, "dados": dados or {}})


def _executar_transferencia():
    from config import GOOGLE_DRIVE_FOLDER_ID

    transferring.set()

    try:
        drive, blob = _get_clients()
        arquivos = drive.list_files(GOOGLE_DRIVE_FOLDER_ID)
        if not arquivos:
            _log("info", "Nenhum arquivo encontrado no Google Drive.")
            _log("fim")
            return

        total = len(arquivos)
        sucessos = 0
        erros = 0

        _log("info", f"Iniciando transferencia de {total} arquivo(s)...")

        for i, arquivo in enumerate(arquivos, start=1):
            nome = arquivo["name"]
            file_id = arquivo["id"]

            try:
                _log("progresso", f"Baixando '{nome}'...", {"atual": i, "total": total})
                stream = drive.download_file(file_id)
                dados = stream.read()

                _log("progresso", f"Enviando '{nome}' para Azure...", {"atual": i, "total": total})
                blob.upload_file(nome, dados)

                _log("sucesso", f"OK: '{nome}' transferido.", {"arquivo": nome, "tamanho": len(dados)})
                sucessos += 1

            except Exception as e:
                _log("erro", f"ERRO: '{nome}' - {e}", {"arquivo": nome, "erro": str(e)})
                erros += 1

        _log("info", f"Resumo: {sucessos} sucesso(s), {erros} erro(s)")
    except Exception as e:
        _log("erro", f"Falha na transferencia: {e}")

    _log("fim")
    transferring.clear()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)
