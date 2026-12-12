"""
AI Money Machine OS (AMMOS) - Multi-Provider Object Storage Abstraction (Phase 8)
Supports:
- LocalStorageProvider (default local disk volume)
- R2S3StorageProvider (Cloudflare R2 / S3 via boto3 when R2_* keys configured)
- CloudinaryStorageProvider (Cloudinary authenticated upload when CLOUDINARY_* configured)
"""

from abc import ABC, abstractmethod
import hashlib
import os
import time
from typing import Optional
import aiofiles
import httpx
from backend.config import settings
from backend.logging import logger


class BaseStorageProvider(ABC):
    """Abstract Base Class for Asset Object Storage."""

    @abstractmethod
    async def upload_bytes(self, data: bytes, destination_path: str, content_type: str = "application/octet-stream") -> str:
        pass

    @abstractmethod
    async def download_bytes(self, storage_path: str) -> bytes:
        pass


class LocalStorageProvider(BaseStorageProvider):
    """Local Filesystem Storage Driver."""

    def __init__(self, base_directory: str = "storage/storage_data"):
        self.base_directory = base_directory

    async def upload_bytes(self, data: bytes, destination_path: str, content_type: str = "application/octet-stream") -> str:
        clean_rel = destination_path.lstrip("/\\").replace("..", "")
        full_path = os.path.join(self.base_directory, clean_rel)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        async with aiofiles.open(full_path, "wb") as f:
            await f.write(data)
        return f"/storage/{clean_rel}"

    async def download_bytes(self, storage_path: str) -> bytes:
        clean_rel = storage_path.lstrip("/\\").replace("..", "")
        full_path = os.path.join(self.base_directory, clean_rel)
        async with aiofiles.open(full_path, "rb") as f:
            return await f.read()


class R2S3StorageProvider(BaseStorageProvider):
    """Cloudflare R2 / AWS S3 storage provider using boto3."""

    def __init__(self):
        import boto3
        endpoint = f"https://{settings.R2_ACCOUNT_ID}.r2.cloudflarestorage.com"
        self.client = boto3.client(
            "s3",
            endpoint_url=endpoint,
            aws_access_key_id=settings.R2_ACCESS_KEY_ID,
            aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
        )
        self.bucket = settings.R2_BUCKET_NAME

    async def upload_bytes(self, data: bytes, destination_path: str, content_type: str = "application/octet-stream") -> str:
        key = destination_path.lstrip("/")
        self.client.put_object(Bucket=self.bucket, Key=key, Body=data, ContentType=content_type)
        return f"{settings.R2_PUBLIC_DOMAIN.rstrip('/')}/{key}"

    async def download_bytes(self, storage_path: str) -> bytes:
        key = storage_path.lstrip("/")
        obj = self.client.get_object(Bucket=self.bucket, Key=key)
        return obj["Body"].read()


class CloudinaryStorageProvider(BaseStorageProvider):
    """Optional Cloudinary Raw/Asset Upload Provider using signed REST API."""

    def __init__(self):
        self.cloud_name = settings.CLOUDINARY_CLOUD_NAME or ""
        self.api_key = settings.CLOUDINARY_API_KEY or ""
        self.api_secret = settings.CLOUDINARY_API_SECRET or ""

    async def upload_bytes(self, data: bytes, destination_path: str, content_type: str = "application/octet-stream") -> str:
        timestamp = int(time.time())
        public_id = destination_path.lstrip("/").replace(".", "_")
        sig_payload = f"public_id={public_id}&timestamp={timestamp}{self.api_secret}"
        signature = hashlib.sha1(sig_payload.encode("utf-8")).hexdigest()
        url = f"https://api.cloudinary.com/v1_1/{self.cloud_name}/raw/upload"
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                url,
                data={"public_id": public_id, "timestamp": str(timestamp), "api_key": self.api_key, "signature": signature},
                files={"file": (os.path.basename(destination_path), data, content_type)},
            )
            resp.raise_for_status()
            return resp.json().get("secure_url", "")

    async def download_bytes(self, storage_path: str) -> bytes:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.get(storage_path)
            resp.raise_for_status()
            return resp.content


def get_storage_provider() -> BaseStorageProvider:
    """Select active storage provider cleanly from runtime configuration."""
    if settings.R2_ACCOUNT_ID and settings.R2_ACCESS_KEY_ID and settings.R2_SECRET_ACCESS_KEY:
        try:
            return R2S3StorageProvider()
        except Exception as exc:
            logger.warning("R2 initialization failed, using local storage", error=str(exc))
    if settings.CLOUDINARY_CLOUD_NAME and settings.CLOUDINARY_API_KEY and settings.CLOUDINARY_API_SECRET:
        return CloudinaryStorageProvider()
    return LocalStorageProvider()


storage_provider = get_storage_provider()