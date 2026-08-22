"""Application-level exception hierarchy for the S3 service layer.

Rather than leaking raw ``botocore`` exceptions (``ClientError``,
``BotoCoreError``) to callers, the service translates them into the domain
specific exceptions defined here. Every exception derives from
:class:`S3ServiceError`, so callers can catch the base class to handle any
service failure, or catch a specific subclass to react to a particular
condition (missing object, denied access, etc.).

The translation from AWS error codes to these classes happens in
:func:`s3_service.decorators.handle_s3_errors`.
"""


class S3ServiceError(Exception):
    """Base exception for all errors raised by the S3 service layer.

    Catch this to handle any failure originating from the service regardless
    of the underlying cause.
    """


class S3ObjectNotFoundError(S3ServiceError):
    """Raised when the requested object (key) does not exist.

    Corresponds to AWS error codes such as ``NoSuchKey`` / ``NoSuchObject``.
    """


class S3BucketNotFoundError(S3ServiceError):
    """Raised when the requested bucket does not exist.

    Corresponds to AWS error codes such as ``NoSuchBucket`` (and a bare
    ``404`` on some head operations).
    """


class S3AccessDeniedError(S3ServiceError):
    """Raised when AWS rejects the request due to insufficient permissions.

    Corresponds to AWS error codes such as ``AccessDenied`` / ``403``.
    """


class S3ConfigurationError(S3ServiceError):
    """Raised when application-side S3 configuration is invalid.

    Used for problems detected before or independently of an AWS call, such as
    contradictory or missing configuration values.
    """


class S3UnexpectedError(S3ServiceError):
    """Raised for any AWS/botocore failure not mapped to a more specific type.

    Acts as the catch-all for unexpected ``ClientError`` codes and
    ``BotoCoreError`` failures (timeouts, connection errors, etc.).
    """
