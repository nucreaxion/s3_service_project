"""Application-facing S3 facade built with composition.

This module defines :class:`S3Service`, the primary entry point of the package.
Rather than exposing a single monolithic class, the facade composes three
focused sub-services -- objects, buckets, and presigned URLs -- each accessible
as an attribute. Construction is handled by ``@classmethod`` factories so that
callers can either let the service build its own client or inject a pre-made
one (useful for testing or sharing a client).
"""

from botocore.client import BaseClient

from .buckets import S3BucketService
from .client import S3ClientFactory
from .config import S3Config
from .objects import S3ObjectService
from .presigned import S3PresignedService


class S3Service:
    """Application-facing S3 facade using composition.

    The facade wires together the sub-services that implement the actual S3
    operations and exposes them as attributes:

    * :attr:`objects` -- object-level operations (put/get/upload/list/...).
    * :attr:`buckets` -- bucket-level operations (create/versioning/policy/...).
    * :attr:`presigned` -- presigned URL generation.

    Prefer the :meth:`create` or :meth:`from_client` factory methods over
    calling the constructor directly.

    Attributes:
        objects: Service for object-level operations, bound to ``bucket``.
        buckets: Service for bucket-level administrative operations.
        presigned: Service for generating presigned upload/download URLs.
    """

    def __init__(
        self,
        bucket: str,
        *,
        client: BaseClient,
        config: S3Config,
    ):
        """Initialize the facade and its composed sub-services.

        Note:
            This constructor requires an already-built ``client``. Most callers
            should use :meth:`create` (which builds a client from config) or
            :meth:`from_client` (which wraps an existing client) instead.

        Args:
            bucket: Name of the S3 bucket the object/presigned services operate
                against.
            client: A pre-constructed ``botocore`` S3 client.
            config: Configuration used to derive the managed-transfer settings
                and behavioral options for the sub-services.
        """
        factory = S3ClientFactory(config)

        self.objects = S3ObjectService(
            client=client,
            bucket=bucket,
            config=config,
            transfer_config=factory.create_transfer_config(),
        )

        self.buckets = S3BucketService(
            client=client,
            config=config,
        )

        self.presigned = S3PresignedService(
            client=client,
            bucket=bucket,
            config=config,
        )

        self._bucket = bucket
        self._client = client
        self._config = config

    @classmethod
    def create(
        cls,
        bucket: str,
        *,
        config: S3Config | None = None,
    ) -> "S3Service":
        """Build a service and its S3 client from configuration.

        This is the most common way to construct the service. A client is
        created via :class:`~s3_service.client.S3ClientFactory`, resolving AWS
        credentials from the standard provider chain.

        Args:
            bucket: Name of the S3 bucket to operate against.
            config: Optional configuration. When omitted, a default
                :class:`~s3_service.config.S3Config` is used.

        Returns:
            A fully initialized :class:`S3Service`.
        """
        config = config or S3Config()
        factory = S3ClientFactory(config)

        return cls(
            bucket=bucket,
            client=factory.create_client(),
            config=config,
        )

    @classmethod
    def from_client(
        cls,
        bucket: str,
        client: BaseClient,
        *,
        config: S3Config | None = None,
    ) -> "S3Service":
        """Build a service around a pre-existing S3 client.

        Useful when a client is created elsewhere (e.g. a shared client, or a
        mock/stub in tests) and should be reused rather than recreated.

        Args:
            bucket: Name of the S3 bucket to operate against.
            client: An existing ``botocore`` S3 client to use.
            config: Optional configuration. When omitted, a default
                :class:`~s3_service.config.S3Config` is used. Note that the
                provided ``client`` is used as-is; ``config`` only affects
                transfer settings and behavioral options.

        Returns:
            A fully initialized :class:`S3Service` backed by ``client``.
        """
        return cls(
            bucket=bucket,
            client=client,
            config=config or S3Config(),
        )

    @property
    def bucket(self) -> str:
        """The name of the bucket this service is bound to."""
        return self._bucket
