import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# MinIO connection settings (running locally via Docker)
MINIO_ENDPOINT   = "http://localhost:9000"
MINIO_ACCESS_KEY = "minioadmin"
MINIO_SECRET_KEY = "minioadmin123"

# IAM Roles with their permission profiles
IAM_ROLES = {
    "Admin": {
        "can_create_bucket": True,
        "can_delete_bucket": True,
        "can_upload":        True,
        "can_download":      True,
        "can_delete_object": True,
        "can_list":          True,
    },
    "Developer": {
        "can_create_bucket": True,
        "can_delete_bucket": False,
        "can_upload":        True,
        "can_download":      True,
        "can_delete_object": True,
        "can_list":          True,
    },
    "ReadOnly": {
        "can_create_bucket": False,
        "can_delete_bucket": False,
        "can_upload":        False,
        "can_download":      True,
        "can_delete_object": False,
        "can_list":          True,
    },
}


def get_s3_client():
    """Create and return a boto3 S3 client connected to the local MinIO server."""
    return boto3.client(
        "s3",
        endpoint_url=MINIO_ENDPOINT,
        aws_access_key_id=MINIO_ACCESS_KEY,
        aws_secret_access_key=MINIO_SECRET_KEY,
        region_name="us-east-1",
    )


def check_minio_connection() -> bool:
    """Ping the MinIO server to verify it is reachable."""
    try:
        client = get_s3_client()
        client.list_buckets()
        return True
    except Exception:
        return False


def list_buckets() -> list[dict]:
    """Return a list of all buckets with their names and creation dates."""
    try:
        client = get_s3_client()
        response = client.list_buckets()
        return response.get("Buckets", [])
    except Exception:
        return []


def create_bucket(bucket_name: str, role: str) -> tuple[bool, str]:
    """Create a new bucket. Checks IAM role permission first."""
    if not IAM_ROLES[role]["can_create_bucket"]:
        return False, f"❌ Access Denied: Role '{role}' does not have permission to create buckets."
    try:
        client = get_s3_client()
        client.create_bucket(Bucket=bucket_name)
        return True, f"✅ Bucket '{bucket_name}' created successfully."
    except ClientError as e:
        return False, f"❌ Error: {e.response['Error']['Message']}"


def delete_bucket(bucket_name: str, role: str) -> tuple[bool, str]:
    """Delete an empty bucket. Checks IAM role permission first."""
    if not IAM_ROLES[role]["can_delete_bucket"]:
        return False, f"❌ Access Denied: Role '{role}' does not have permission to delete buckets."
    try:
        client = get_s3_client()
        client.delete_bucket(Bucket=bucket_name)
        return True, f"✅ Bucket '{bucket_name}' deleted successfully."
    except ClientError as e:
        return False, f"❌ Error: {e.response['Error']['Message']}"


def list_objects(bucket_name: str) -> list[dict]:
    """Return a list of objects inside a bucket."""
    try:
        client = get_s3_client()
        response = client.list_objects_v2(Bucket=bucket_name)
        return response.get("Contents", [])
    except Exception:
        return []


def upload_file(bucket_name: str, file_bytes: bytes, file_name: str, role: str) -> tuple[bool, str]:
    """Upload a file to a bucket. Checks IAM role permission first."""
    if not IAM_ROLES[role]["can_upload"]:
        return False, f"❌ Access Denied: Role '{role}' does not have permission to upload files."
    try:
        import io
        client = get_s3_client()
        client.upload_fileobj(io.BytesIO(file_bytes), bucket_name, file_name)
        return True, f"✅ File '{file_name}' uploaded to bucket '{bucket_name}'."
    except ClientError as e:
        return False, f"❌ Upload Error: {e.response['Error']['Message']}"


def download_file(bucket_name: str, object_name: str, role: str) -> tuple[bool, bytes | str]:
    """Download a file from a bucket. Checks IAM role permission first."""
    if not IAM_ROLES[role]["can_download"]:
        return False, f"❌ Access Denied: Role '{role}' does not have permission to download files."
    try:
        import io
        client = get_s3_client()
        buffer = io.BytesIO()
        client.download_fileobj(bucket_name, object_name, buffer)
        return True, buffer.getvalue()
    except ClientError as e:
        return False, f"❌ Download Error: {e.response['Error']['Message']}"


def delete_object(bucket_name: str, object_name: str, role: str) -> tuple[bool, str]:
    """Delete an object from a bucket. Checks IAM role permission first."""
    if not IAM_ROLES[role]["can_delete_object"]:
        return False, f"❌ Access Denied: Role '{role}' does not have permission to delete objects."
    try:
        client = get_s3_client()
        client.delete_object(Bucket=bucket_name, Key=object_name)
        return True, f"✅ Object '{object_name}' deleted from bucket '{bucket_name}'."
    except ClientError as e:
        return False, f"❌ Delete Error: {e.response['Error']['Message']}"
