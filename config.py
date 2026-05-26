import json
import os
import tempfile
from pathlib import Path

from dotenv import load_dotenv

_BASE_DIR = Path(__file__).parent.resolve()
load_dotenv(_BASE_DIR / ".env")


AZURE_CONNECTION_STRING = os.getenv(
    "AZURE_CONNECTION_STRING",
    "BlobEndpoint=https://stodsm6p2.blob.core.windows.net/;QueueEndpoint=https://stodsm6p2.queue.core.windows.net/;FileEndpoint=https://stodsm6p2.file.core.windows.net/;TableEndpoint=https://stodsm6p2.table.core.windows.net/;SharedAccessSignature=sv=2026-02-06&ss=b&srt=sco&sp=rwdlaciytfx&se=2026-06-08T20:41:40Z&st=2026-05-25T12:26:40Z&spr=https,http&sig=4ZaFti31frOhQfvDnNOlFPaad%2FgAjEeDiiGS8AlxJfU%3D",
)
AZURE_CONTAINER_NAME = os.getenv("AZURE_CONTAINER_NAME", "aluno-everton")

GOOGLE_DRIVE_FOLDER_ID = os.getenv("GOOGLE_DRIVE_FOLDER_ID", "")

# Suporta: arquivo local OU variavel de ambiente (Vercel)
_GOOGLE_SA_FILE = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "service-account.json")
_GOOGLE_SA_JSON = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")

if _GOOGLE_SA_JSON:
    _tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
    _tmp.write(_GOOGLE_SA_JSON)
    _tmp.close()
    GOOGLE_SERVICE_ACCOUNT_FILE = _tmp.name
else:
    GOOGLE_SERVICE_ACCOUNT_FILE = str(_BASE_DIR / _GOOGLE_SA_FILE)
