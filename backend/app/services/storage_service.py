import os
from typing import Optional
import boto3
from botocore.client import Config
from app.core.config import settings


class StorageService:
    """
    Section 4 & 10 Object Storage Abstraction:
    Stores uploaded photos and resolution evidence in private S3/MinIO object storage
    (or local directory in local dev mode), keeping only object keys in PostgreSQL.
    """

    def __init__(self) -> None:
        self.backend = settings.STORAGE_BACKEND.lower()
        if self.backend == "s3":
            self.s3 = boto3.client(
                "s3",
                endpoint_url=settings.S3_ENDPOINT_URL,
                aws_access_key_id=settings.S3_ACCESS_KEY,
                aws_secret_access_key=settings.S3_SECRET_KEY,
                region_name=settings.S3_REGION,
                config=Config(signature_version="s3v4"),
            )
            self._ensure_bucket()
        else:
            os.makedirs(settings.LOCAL_STORAGE_PATH, exist_ok=True)

    def _ensure_bucket(self) -> None:
        try:
            self.s3.head_bucket(Bucket=settings.S3_BUCKET_NAME)
        except Exception:
            try:
                self.s3.create_bucket(Bucket=settings.S3_BUCKET_NAME)
            except Exception:
                pass

    def put_bytes(self, object_key: str, data: bytes, content_type: str) -> str:
        if self.backend == "s3":
            self.s3.put_object(
                Bucket=settings.S3_BUCKET_NAME,
                Key=object_key,
                Body=data,
                ContentType=content_type,
            )
            return object_key

        full_path = os.path.join(settings.LOCAL_STORAGE_PATH, object_key)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "wb") as f:
            f.write(data)
        return object_key

    def get_bytes(self, object_key: str) -> Optional[bytes]:
        if self.backend == "s3":
            try:
                resp = self.s3.get_object(Bucket=settings.S3_BUCKET_NAME, Key=object_key)
                return resp["Body"].read()
            except Exception:
                return None

        full_path = os.path.join(settings.LOCAL_STORAGE_PATH, object_key)
        if not os.path.exists(full_path):
            return None
        with open(full_path, "rb") as f:
            return f.read()

    def delete_bytes(self, object_key: str) -> None:
        if self.backend == "s3":
            try:
                self.s3.delete_object(Bucket=settings.S3_BUCKET_NAME, Key=object_key)
            except Exception:
                pass
            return

        full_path = os.path.join(settings.LOCAL_STORAGE_PATH, object_key)
        if os.path.exists(full_path):
            os.remove(full_path)


storage_service = StorageService()
