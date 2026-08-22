"""Bucket-level S3 administrative operations.

This module defines :class:`S3BucketService`, which groups operations that act
on buckets as a whole rather than individual objects: creation and deletion,
versioning, server-side encryption (SSE-S3 and SSE-KMS), public-access
blocking, and lifecycle configuration.

Every AWS-touching method is wrapped with
:func:`~s3_service.decorators.handle_s3_errors` so failures surface as the
package's domain exceptions.
"""

from botocore.client import BaseClient

from .config import S3Config
from .decorators import handle_s3_errors


class S3BucketService:
    """Performs bucket-level administrative operations.

    Unlike :class:`~s3_service.objects.S3ObjectService`, this service is not
    bound to a single bucket: each method takes the target ``bucket`` name as
    an argument, so one instance can administer many buckets.
    """

    def __init__(
        self,
        client: BaseClient,
        config: S3Config,
    ):
        """Initialize the bucket service.

        Args:
            client: A configured ``botocore`` S3 client.
            config: Service configuration. ``region_name`` in particular
                affects bucket-creation semantics (see :meth:`create`).
        """
        self._client = client
        self._config = config

    @handle_s3_errors("CreateBucket")
    def create(self, bucket: str) -> None:
        """Create a new bucket.

        Handles the AWS special case where ``us-east-1`` must *not* be given a
        ``LocationConstraint``, while every other region requires one.

        Args:
            bucket: Name of the bucket to create.
        """
        if self._config.region_name == "us-east-1":
            self._client.create_bucket(Bucket=bucket)
            return

        self._client.create_bucket(
            Bucket=bucket,
            CreateBucketConfiguration={
                "LocationConstraint": self._config.region_name
            },
        )

    @handle_s3_errors("DeleteBucket")
    def delete(self, bucket: str) -> None:
        """Delete a bucket.

        Note:
            AWS requires the bucket to be empty before it can be deleted.

        Args:
            bucket: Name of the bucket to delete.
        """
        self._client.delete_bucket(Bucket=bucket)

    @handle_s3_errors("PutBucketVersioning")
    def enable_versioning(self, bucket: str) -> None:
        """Enable object versioning on a bucket.

        Args:
            bucket: Name of the bucket to enable versioning on.
        """
        self._client.put_bucket_versioning(
            Bucket=bucket,
            VersioningConfiguration={"Status": "Enabled"},
        )

    @handle_s3_errors("PutBucketVersioning")
    def suspend_versioning(self, bucket: str) -> None:
        """Suspend object versioning on a bucket.

        Existing versions are retained; new writes stop creating versions.

        Args:
            bucket: Name of the bucket to suspend versioning on.
        """
        self._client.put_bucket_versioning(
            Bucket=bucket,
            VersioningConfiguration={"Status": "Suspended"},
        )

    @handle_s3_errors("GetBucketVersioning")
    def versioning_status(self, bucket: str) -> str | None:
        """Return the current versioning status of a bucket.

        Args:
            bucket: Name of the bucket to query.

        Returns:
            ``"Enabled"`` or ``"Suspended"`` if versioning has been configured,
            otherwise ``None`` if versioning was never enabled.
        """
        response = self._client.get_bucket_versioning(
            Bucket=bucket
        )
        return response.get("Status")

    @handle_s3_errors("PutBucketEncryption")
    def enable_s3_managed_encryption(self, bucket: str) -> None:
        """Enable default server-side encryption using SSE-S3 (AES-256).

        Configures the bucket so new objects are encrypted at rest with
        S3-managed keys.

        Args:
            bucket: Name of the bucket to configure.
        """
        self._client.put_bucket_encryption(
            Bucket=bucket,
            ServerSideEncryptionConfiguration={
                "Rules": [
                    {
                        "ApplyServerSideEncryptionByDefault": {
                            "SSEAlgorithm": "AES256"
                        }
                    }
                ]
            },
        )

    @handle_s3_errors("PutBucketEncryption")
    def enable_kms_encryption(
        self,
        bucket: str,
        kms_key_arn: str,
    ) -> None:
        """Enable default server-side encryption using SSE-KMS.

        Configures the bucket so new objects are encrypted at rest with the
        specified KMS key, and enables an S3 Bucket Key to reduce KMS request
        costs.

        Args:
            bucket: Name of the bucket to configure.
            kms_key_arn: ARN (or key ID) of the KMS key to use as the default
                encryption key.
        """
        self._client.put_bucket_encryption(
            Bucket=bucket,
            ServerSideEncryptionConfiguration={
                "Rules": [
                    {
                        "ApplyServerSideEncryptionByDefault": {
                            "SSEAlgorithm": "aws:kms",
                            "KMSMasterKeyID": kms_key_arn,
                        },
                        "BucketKeyEnabled": True,
                    }
                ]
            },
        )

    @handle_s3_errors("PutPublicAccessBlock")
    def block_public_access(self, bucket: str) -> None:
        """Enable all four public-access-block settings on a bucket.

        Blocks public ACLs and bucket policies entirely, a recommended
        hardening step for buckets that should never be publicly accessible.

        Args:
            bucket: Name of the bucket to lock down.
        """
        self._client.put_public_access_block(
            Bucket=bucket,
            PublicAccessBlockConfiguration={
                "BlockPublicAcls": True,
                "IgnorePublicAcls": True,
                "BlockPublicPolicy": True,
                "RestrictPublicBuckets": True,
            },
        )

    @handle_s3_errors("PutBucketLifecycleConfiguration")
    def configure_lifecycle(
        self,
        bucket: str,
        rules: list[dict],
    ) -> None:
        """Apply a lifecycle configuration to a bucket.

        Replaces any existing lifecycle configuration with the supplied rules
        (e.g. transition to cheaper storage classes or expire old objects).

        Args:
            bucket: Name of the bucket to configure.
            rules: A list of lifecycle rule dictionaries in the shape expected
                by the S3 ``put_bucket_lifecycle_configuration`` API.
        """
        self._client.put_bucket_lifecycle_configuration(
            Bucket=bucket,
            LifecycleConfiguration={"Rules": rules},
        )
