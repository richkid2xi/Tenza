import boto3
import uuid
import logging
from botocore.exceptions import NoCredentialsError
from django.conf import settings

logger = logging.getLogger(__name__)


class S3StorageService:

    def __init__(self):
        self.s3_client = boto3.client(
            "s3",
            endpoint_url=settings.SUPABASE_S3_ENDPOINT,
            aws_access_key_id=settings.SUPABASE_S3_ACCESS_KEY,
            aws_secret_access_key=settings.SUPABASE_S3_SECRET_KEY,
            region_name=settings.SUPABASE_S3_REGION,
        )
        self.bucket_name = settings.SUPABASE_BUCKET

    def build_user_file_path(self, user_id, filename, storage_type):
        """Builds a unique file path for the user's file using user is and filename in S3."""
        ext = filename.split(".")[-1]
        unique_name = f"{uuid.uuid4()}.{ext}"
        return f"{storage_type}/{user_id}/{unique_name}"

    def generate_presigned_upload_url(
        self, user_id, file_name, expiration=3600
    ) -> str | None:
        """-
        Generates a presigned URL for uploading a file to S3.
        :param user_id: The ID of the user uploading the file.
        :param file_name: The name of the file to be uploaded (including path if needed).
        :param expiration: Time in seconds for the presigned URL to remain valid.
        :return: The presigned URL or None if an error occurs.
        """
        file_path = self.build_user_file_path(
            user_id, file_name, storage_type="uploads"
        )
        try:
            response = self.s3_client.generate_presigned_url(
                "put_object",
                Params={"Bucket": self.bucket_name, "Key": file_path},
                ExpiresIn=expiration,
            )
            return response
        except NoCredentialsError:
            logger.error("S3 credentials not found.")
            return None
        except Exception as e:
            logger.error(f"Error generating presigned URL: {e}")
            return None

    def generate_presigned_download_url(
        self, user_id, file_name, expiration=3600
    ) -> str | None:
        """
        Generates a presigned URL for downloading a file from S3.
        :param user_id: The ID of the user downloading the file.
        :param file_name: The name of the file to be downloaded (including path if needed).
        :param expiration: Time in seconds for the presigned URL to remain valid.
        :return: The presigned URL or None if an error occurs.
        """
        file_path = self.build_user_file_path(
            user_id, file_name, storage_type="uploads"
        )
        try:
            response = self.s3_client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket_name, "Key": file_path},
                ExpiresIn=expiration,
            )
            return response
        except NoCredentialsError:
            logger.error("S3 credentials not found.")
            return None
        except Exception as e:
            logger.error(f"Error generating presigned URL: {e}")
            return None
