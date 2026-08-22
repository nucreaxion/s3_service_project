"""Immutable configuration model for the S3 service layer.

This module defines :class:`S3Config`, a frozen dataclass that centralizes
every tunable parameter used to build the underlying ``boto3`` client and
managed-transfer settings. Keeping configuration in a single immutable object
makes the service easy to construct, test, and reason about, and prevents
accidental mutation of settings after a client has been created.
"""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class S3Config:
    """Typed, immutable configuration for :class:`~s3_service.service.S3Service`.

    An instance of this class fully describes how the S3 client should behave:
    which region to target, how aggressively to retry, connection/read
    timeouts, and how large uploads/downloads should be parallelized via
    ``boto3`` managed transfers. The dataclass is ``frozen`` (hashable and
    read-only) and uses ``slots`` for a smaller memory footprint.

    Attributes:
        region_name: AWS region the client operates against (e.g.
            ``"us-east-1"``). Also affects bucket creation semantics.
        connect_timeout: Maximum time, in seconds, to wait while establishing a
            connection to AWS before failing.
        read_timeout: Maximum time, in seconds, to wait for a response on an
            established connection before failing.
        max_attempts: Total number of attempts (initial request plus retries)
            botocore will make for a retryable request, using ``standard``
            retry mode.
        multipart_threshold: File/payload size, in bytes, at or above which
            managed transfers switch to a multipart upload/download. Defaults
            to 64 MiB.
        multipart_chunksize: Size, in bytes, of each part in a multipart
            transfer. Defaults to 16 MiB.
        max_concurrency: Maximum number of threads used to perform a managed
            multipart transfer concurrently.
        use_threads: Whether managed transfers may use threads for concurrent
            part processing. Set to ``False`` to force sequential transfers.
        expected_bucket_owner: Optional AWS account ID. When set, requests
            assert the bucket is owned by this account (via
            ``ExpectedBucketOwner``), guarding against bucket-sniping and
            misconfiguration. ``None`` disables the check.
    """

    region_name: str = "us-east-1"
    connect_timeout: int = 5
    read_timeout: int = 60
    max_attempts: int = 5
    multipart_threshold: int = 64 * 1024 * 1024
    multipart_chunksize: int = 16 * 1024 * 1024
    max_concurrency: int = 10
    use_threads: bool = True
    expected_bucket_owner: str | None = None
