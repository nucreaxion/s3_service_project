# s3_service_project
S3 Services Project
# S3 Service

A production-grade, typed Python wrapper around AWS S3 built on `boto3`, designed around clean architecture principles: composition over inheritance, factory constructors, centralized error handling, and fully typed data models.

[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![boto3](https://img.shields.io/badge/boto3-1.34%2B-orange.svg)](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Typing: strict](https://img.shields.io/badge/typing-strict-informational.svg)](https://docs.python.org/3/library/typing.html)

---

## Why this project

Most examples of using AWS S3 in Python are single-file scripts with hardcoded credentials, no error handling, and no separation of concerns. This project demonstrates how I structure a **real, maintainable service layer**:

- **Composition over inheritance** — a thin `S3Service` facade delegates to focused sub-services (`objects`, `buckets`, `presigned`) instead of a monolithic god-class.
- **Factory constructors** — `@classmethod` factories (`S3Service.create`, `S3Service.from_client`) separate object construction from business logic and make testing trivial.
- **Centralized error handling** — a single `@handle_s3_errors` decorator translates raw `botocore` exceptions into a clean, application-level exception hierarchy.
- **Typed, immutable models** — `frozen`, `slots=True` dataclasses for config and return types.
- **Security by default** — no credentials in source; relies on the standard AWS provider chain, with helpers for encryption, versioning, and public-access blocking.

---

## Features

| Area | Capabilities |
|------|--------------|
| **Objects** | put/get bytes, managed multipart upload/download (file & file-like), copy, delete, batch delete, existence checks, metadata, lazy paginated listing |
| **Buckets** | create/delete, versioning (enable/suspend/status), SSE-S3 & SSE-KMS encryption, public-access block, lifecycle rules |
| **Presigned URLs** | time-limited upload & download URLs with expiry validation |
| **Reliability** | configurable retries, connection/read timeouts, tuned multipart transfer settings |
| **Type safety** | full type hints, immutable dataclass models |

---

## Architecture

```
s3_service/
├── service.py       # S3Service facade (composition root)
├── client.py        # S3ClientFactory — builds boto3 client + TransferConfig
├── config.py        # S3Config — immutable, typed configuration
├── objects.py       # S3ObjectService — object-level operations
├── buckets.py       # S3BucketService — bucket-level operations
├── presigned.py     # S3PresignedService — presigned URL generation
├── models.py        # Typed return models (S3ObjectInfo, S3ObjectMetadata)
├── decorators.py    # handle_s3_errors — error-translation decorator
└── exceptions.py    # Application-level exception hierarchy
```

The `S3Service` facade wires the sub-services together, each responsible for a single slice of the S3 API. This keeps every module small, testable, and easy to reason about.

---

## Installation

```bash
git clone https://github.com/{{GITHUB_USERNAME}}/s3-service.git
cd s3-service
```

Then set up an isolated environment using **either** `venv` or `conda`.

**Option A — venv (standard library)**

```bash
python3 -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**Option B — conda**

```bash
conda create -n s3-service python=3.10 -y
conda activate s3-service
pip install -r requirements.txt
```

> Requires Python 3.10+.

## Configuring AWS credentials

Credentials are **never** stored in source. Use any standard AWS credential provider — IAM roles, an AWS profile, or environment variables:

```bash
export AWS_ACCESS_KEY_ID=...
export AWS_SECRET_ACCESS_KEY=...
export AWS_DEFAULT_REGION=us-east-1
```

---

## Quick start

```python
from s3_service import S3Config, S3Service

config = S3Config(region_name="us-east-1")

s3 = S3Service.create(bucket="my-production-bucket", config=config)

# Upload
s3.objects.put_bytes(key="hello.txt", data=b"Hello from S3", content_type="text/plain")

# Download
print(s3.objects.get_bytes("hello.txt").decode())

# List (lazy, paginated)
for obj in s3.objects.iter_objects(prefix="logs/"):
    print(obj.key, obj.size)

# Presigned download URL (valid 15 min)
url = s3.presigned.download_url("hello.txt", expires_seconds=900)
```

### Error handling

```python
from s3_service import S3ObjectNotFoundError

try:
    data = s3.objects.get_bytes("missing.txt")
except S3ObjectNotFoundError:
    ...  # clean, typed exception instead of a raw botocore ClientError
```

---

## Design highlights

- **Facade + composition:** `S3Service` owns `.objects`, `.buckets`, `.presigned`, each an independent unit.
- **Factory methods:** construct from the default provider chain (`create`) or inject a pre-built client for testing (`from_client`).
- **Decorator-based error translation:** one place maps AWS error codes → domain exceptions (`S3ObjectNotFoundError`, `S3BucketNotFoundError`, `S3AccessDeniedError`, `S3UnexpectedError`).
- **Managed transfers:** multipart thresholds/chunk sizes and concurrency are configurable via `S3Config`.
- **Batch-safe deletes:** `delete_many` automatically chunks into AWS's 1000-key limit.

---

## Tech stack

- Python 3.10+
- boto3 / botocore

---

## License

Released under the MIT License. See [LICENSE](LICENSE).

---

## Contact

**Adekunle Adesakin**

- Email: [nucreaxion@aol.com]
(mailto:nucreaxion@aol.com)
- LinkedIn: [](
- Portfolio: [{{PORTFOLIO_URL}}]({{PORTFOLIO_URL}})

*Open to opportunities — feel free to reach out.*
