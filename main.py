from config import (
    AZURE_CONNECTION_STRING,
    AZURE_CONTAINER_NAME,
    GOOGLE_DRIVE_FOLDER_ID,
    GOOGLE_SERVICE_ACCOUNT_FILE,
)
from google_drive_client import GoogleDriveClient
from azure_blob_client import AzureBlobClient


def listar_origem(drive_client: GoogleDriveClient, folder_id: str):
    """Função para listar os dados de origem (Google Drive)."""
    print(f"\n--- Listando arquivos da pasta {folder_id} no Google Drive ---")
    arquivos = drive_client.list_files(folder_id)
    if not arquivos:
        print("Nenhum arquivo encontrado.")
        return []

    for arquivo in arquivos:
        size = arquivo.get("size", "desconhecido")
        print(f"  [{arquivo['id']}] {arquivo['name']} ({size} bytes)")

    return arquivos


def listar_destino(blob_client: AzureBlobClient):
    """Função para listar os dados de destino (Azure Blob Storage)."""
    print(f"\n--- Listando blobs no contêiner '{blob_client.container_name}' ---")
    blobs = blob_client.list_blobs()
    if not blobs:
        print("Nenhum blob encontrado.")
        return []

    for blob in blobs:
        print(f"  {blob['name']} ({blob['size']} bytes) - {blob['last_modified']}")

    return blobs


def transferir_arquivos(drive_client: GoogleDriveClient, blob_client: AzureBlobClient, folder_id: str):
    """Faz a copia dos arquivos do Google Drive para o Azure Blob Storage."""
    arquivos = drive_client.list_files(folder_id)
    if not arquivos:
        print("\nNenhum arquivo para transferir.")
        return

    total = len(arquivos)
    sucessos = 0
    erros = 0

    print(f"\n--- Iniciando transferencia de {total} arquivo(s) ---")

    for i, arquivo in enumerate(arquivos, start=1):
        nome = arquivo["name"]
        file_id = arquivo["id"]

        try:
            print(f"[{i}/{total}] Baixando '{nome}' do Google Drive...")
            stream = drive_client.download_file(file_id)
            dados = stream.read()

            print(f"[{i}/{total}] Enviando '{nome}' para Azure Blob Storage...")
            blob_client.upload_file(nome, dados)

            print(f"[{i}/{total}] OK: '{nome}' transferido com sucesso.")
            sucessos += 1

        except Exception as e:
            print(f"[{i}/{total}] ERRO: '{nome}' - {e}")
            erros += 1

    print(f"\n--- Resumo: {sucessos} sucesso(s), {erros} erro(s) ---")


def main():
    if not GOOGLE_DRIVE_FOLDER_ID:
        print("ERRO: Defina GOOGLE_DRIVE_FOLDER_ID no arquivo .env")
        return

    print("Inicializando clientes...")
    drive_client = GoogleDriveClient(GOOGLE_SERVICE_ACCOUNT_FILE)
    blob_client = AzureBlobClient(AZURE_CONNECTION_STRING, AZURE_CONTAINER_NAME)
    blob_client.ensure_container_exists()

    listar_origem(drive_client, GOOGLE_DRIVE_FOLDER_ID)
    listar_destino(blob_client)

    transferir_arquivos(drive_client, blob_client, GOOGLE_DRIVE_FOLDER_ID)

    print("\nFinalizando listagem apos transferencia:")
    listar_destino(blob_client)


if __name__ == "__main__":
    main()
