from azure.storage.blob import BlobServiceClient
from azure.core.exceptions import ResourceNotFoundError


class AzureBlobClient:
    def __init__(self, connection_string: str, container_name: str):
        self.container_name = container_name
        self.service_client = BlobServiceClient.from_connection_string(connection_string)
        self.container_client = self.service_client.get_container_client(container_name)

    def ensure_container_exists(self):
        """Cria o contêiner se não existir."""
        try:
            self.container_client.get_container_properties()
        except ResourceNotFoundError:
            self.container_client.create_container()
            print(f"Contêiner '{self.container_name}' criado.")

    def list_blobs(self):
        """Lista todos os blobs do contêiner."""
        blobs = self.container_client.list_blobs()
        return [
            {"name": blob.name, "size": blob.size, "last_modified": blob.last_modified}
            for blob in blobs
        ]

    def upload_file(self, blob_name: str, data: bytes):
        """Faz upload de bytes para um blob."""
        blob_client = self.container_client.get_blob_client(blob_name)
        blob_client.upload_blob(data, overwrite=True)
