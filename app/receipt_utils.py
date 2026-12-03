
import os
import uuid
import mimetypes

from flask import current_app
from werkzeug.datastructures import FileStorage
from supabase import create_client


MAX_RECEIPT_SIZE = 5 * 1024 * 1024  # 5 MB

ALLOWED_EXTENSIONS = {
    "pdf": b"%PDF-",
    "jpg": b"\xff\xd8\xff",
    "jpeg": b"\xff\xd8\xff",
    "png": b"\x89PNG\r\n\x1a\n"
}


def get_supabase_client():
    """
    Return a cached Supabase client for the current Flask application.
    """

    if "supabase_client" not in current_app.extensions:

        supabase_url = current_app.config.get("SUPABASE_URL")
        supabase_key = current_app.config.get(
            "SUPABASE_SERVICE_KEY"
        )

        if not supabase_url or not supabase_key:
            raise RuntimeError(
                "Supabase configuration is missing. "
                "Configure SUPABASE_URL and SUPABASE_SERVICE_KEY."
            )

        current_app.extensions["supabase_client"] = create_client(
            supabase_url,
            supabase_key
        )

    return current_app.extensions["supabase_client"]


def get_receipt_bucket():
    """
    Return the configured private Supabase Storage bucket.
    """

    client = get_supabase_client()

    bucket_name = current_app.config.get(
        "SUPABASE_BUCKET",
        "expense-receipts"
    )

    return client.storage.from_(bucket_name)


def save_receipt(file):
    """
    Validate and upload an expense receipt to Supabase.

    Returns the generated storage path.
    Returns None if no file was uploaded.
    Raises ValueError if the file is invalid.
    """

    if not isinstance(file, FileStorage):
        return None

    if not file.filename:
        return None

    original_extension = file.filename.rsplit(".", 1)

    if len(original_extension) != 2:
        raise ValueError("Invalid receipt filename.")

    extension = original_extension[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Only PDF, JPG, JPEG and PNG receipts are allowed."
        )

    stream = file.stream

    stream.seek(0, os.SEEK_END)
    file_size = stream.tell()
    stream.seek(0)

    if file_size == 0:
        raise ValueError("The uploaded receipt is empty.")

    if file_size > MAX_RECEIPT_SIZE:
        raise ValueError("Receipt size must not exceed 5 MB.")

    expected_signature = ALLOWED_EXTENSIONS[extension]

    actual_signature = stream.read(
        len(expected_signature)
    )

    stream.seek(0)

    if actual_signature != expected_signature:
        raise ValueError(
            "The file content does not match its extension."
        )

    # Generate a unique filename.
    generated_filename = f"{uuid.uuid4().hex}.{extension}"

    # Determine the content type.
    content_type = mimetypes.guess_type(
        generated_filename
    )[0]

    if not content_type:
        content_type = "application/octet-stream"

    # Read validated file content.
    file_bytes = stream.read()

    if len(file_bytes) != file_size:
        raise ValueError("Could not read the complete receipt.")

    # Upload to private Supabase Storage.
    try:
        bucket = get_receipt_bucket()

        bucket.upload(
            path=generated_filename,
            file=file_bytes,
            file_options={
                "content-type": content_type,
                "cache-control": "3600",
                "upsert": "false"
            }
        )

    except Exception as error:
        current_app.logger.exception(
            "Supabase receipt upload failed."
        )

        raise RuntimeError(
            "Could not upload the receipt. Please try again."
        ) from error

    return generated_filename


def delete_receipt(filename):
    """
    Delete a receipt from Supabase Storage.

    The filename must be a simple generated storage filename.
    """

    if not filename:
        return

    # Prevent directory traversal.
    if os.path.basename(filename) != filename:
        current_app.logger.warning(
            "Rejected invalid receipt storage path."
        )
        return

    try:
        bucket = get_receipt_bucket()

        bucket.remove([filename])

    except Exception:
        # Log cleanup failures without breaking the main operation.
        current_app.logger.exception(
            "Could not delete receipt from Supabase: %s",
            filename
        )
