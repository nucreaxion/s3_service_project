"""Factory for constructing boto3 S3 clients and managed-transfer settings.

This module isolates all ``boto3``/``botocore`` construction details behind
:class:`S3ClientFactory`. Separating client creation from the service logic
keeps the rest of the package free of AWS SDK wiring and makes it easy to
customize timeouts, retries, and transfer tuning from a single
:class:`~s3_service.config.S3Config`.
"""

import boto3
from boto3.s3.transfer import TransferConfig
from botocore.client import BaseClient
from botocore.config import Config

from .config import S3Config


class S3ClientFactory:
    """Builds configured S3 clients and transfer configs from an ``S3Config``.

    The factory reads timeout, retry, region, and multipart-transfer settings
    from the supplied :class:`~s3_service.config.S3Config` and applies them
    consistently to every client and transfer configuration it produces.

    Credentials are intentionally *not* handled here: clients are created from
    a default ``boto3.Session``, which resolves credentials via the standard
    AWS provider chain (environment variables, shared config/credentials files,
    IAM roles, etc.).
    """

    def __init__(self, config: S3Config):
        """Initialize the factory.

        Args:
            config: Immutable configuration describing region, timeouts,
                retry behavior, and managed-transfer tuning.
        """
        self._config = config

    def create_client(self) -> BaseClient:
        """Create a new boto3 S3 client using the configured settings.

        Builds a ``botocore.config.Config`` from the region, connection/read
        timeouts, and retry policy (using ``standard`` retry mode), then
        instantiates an ``s3`` client from a fresh ``boto3.Session``.

        Returns:
            A configured ``botocore`` S3 client ready to issue requests.
        """
        boto_config = Config(
            region_name=self._config.region_name,
            connect_timeout=self._config.connect_timeout,
            read_timeout=self._config.read_timeout,
            retries={
                "max_attempts": self._config.max_attempts,
                "mode": "standard",
            },
        )

        session = boto3.Session()

        return session.client(
            "s3",
            config=boto_config,
        )

    def create_transfer_config(self) -> TransferConfig:
        """Create a managed-transfer configuration for uploads/downloads.

        The returned :class:`~boto3.s3.transfer.TransferConfig` controls when
        boto3 switches to multipart transfers and how much concurrency it uses,
        based on the multipart threshold, chunk size, concurrency, and
        threading options in the config.

        Returns:
            A ``TransferConfig`` suitable for ``upload_file`` / ``download_file``
            and their file-object variants.
        """
        return TransferConfig(
            multipart_threshold=self._config.multipart_threshold,
            multipart_chunksize=self._config.multipart_chunksize,
            max_concurrency=self._config.max_concurrency,
            use_threads=self._config.use_threads,
        )
