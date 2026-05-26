import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
import io

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]


class GoogleDriveClient:
    def __init__(self, service_account_file: str):
        self.service_account_file = service_account_file
        self.service = self._authenticate()

    def _authenticate(self):
        if not os.path.exists(self.service_account_file):
            raise FileNotFoundError(
                f"Arquivo de service account não encontrado: {self.service_account_file}"
            )
        creds = service_account.Credentials.from_service_account_file(
            self.service_account_file, scopes=SCOPES
        )
        return build("drive", "v3", credentials=creds)

    def list_files(self, folder_id: str):
        """Lista arquivos (não pastas) dentro da pasta especificada."""
        files = []
        page_token = None
        query = (
            f"'{folder_id}' in parents and trashed = false and mimeType != 'application/vnd.google-apps.folder'"
        )

        while True:
            response = (
                self.service.files()
                .list(
                    q=query,
                    spaces="drive",
                    fields="nextPageToken, files(id, name, mimeType, size)",
                    pageToken=page_token,
                )
                .execute()
            )
            files.extend(response.get("files", []))
            page_token = response.get("nextPageToken")
            if not page_token:
                break

        return files

    def list_folders(self, parent_folder_id: str):
        """Lista subpastas dentro da pasta especificada."""
        folders = []
        page_token = None
        query = (
            f"'{parent_folder_id}' in parents and trashed = false and mimeType = 'application/vnd.google-apps.folder'"
        )

        while True:
            response = (
                self.service.files()
                .list(
                    q=query,
                    spaces="drive",
                    fields="nextPageToken, files(id, name)",
                    pageToken=page_token,
                )
                .execute()
            )
            folders.extend(response.get("files", []))
            page_token = response.get("nextPageToken")
            if not page_token:
                break

        return folders

    def download_file(self, file_id: str):
        """Baixa o conteúdo de um arquivo do Google Drive."""
        request = self.service.files().get_media(fileId=file_id)
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
        fh.seek(0)
        return fh
