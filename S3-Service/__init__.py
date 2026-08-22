"""A production-oriented, typed Python wrapper around AWS S3.

This package exposes a small, composable service layer over ``boto3`` for
working with S3 buckets and objects. The primary entry point is
:class:`~s3_service.service.S3Service`, a facade that composes focused
sub-services for object operations, bucket administration, and presigned URL
generation.

Public API:
    * :class:`S3Config` -- immutable configuration for the service and client.
    * :class:`S3Service` -- the application-facing facade.
    * The exception hierarchy rooted at :class:`S3ServiceError`.

Example:
    >>> from s3_service import S3Config, S3Service
    >>> s3 = S3Service.create(bucket="my-bucket", config=S3Config())
    >>> s3.objects.put_bytes("hello.txt", b"hi", content_type="text/plain")

AWS credentials are never read from source code; they are resolved via the
standard AWS credential provider chain.
"""

from .config import S3Config
from .exceptions import (
    S3AccessDeniedError,
    S3BucketNotFoundError,
    S3ObjectNotFoundError,
    S3ServiceError,
    S3UnexpectedError,
)
from .service import S3Service

__all__ = [
    "S3Config",
    "S3Service",
    "S3ServiceError",
    "S3AccessDeniedError",
    "S3BucketNotFoundError",
    "S3ObjectNotFoundError",
    "S3UnexpectedError",
]
