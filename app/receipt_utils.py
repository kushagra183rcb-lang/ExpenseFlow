
import os
import uuid

from flask import current_app
from werkzeug.datastructures import FileStorage


MAX_RECEIPT_SIZE = 5 * 1024 * 1024  # 5 MB

ALLOWED_EXTENSIONS = {
    "pdf": b"%PDF-",
    "jpg": b"\xff\xd8\xff",
    "jpeg": b"\xff\xd8\xff",
    "png": b"\x89PNG\r\n\x1a\n"
}


def save_receipt(file):
    """
    Validate and save an uploaded receipt.

    Returns the generated filename.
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
    actual_signature = stream.read(len(expected_signature))
    stream.seek(0)

    if actual_signature != expected_signature:
        raise ValueError(
            "The file content does not match its extension."
        )

    # Generate a random filename instead of trusting the user's filename.
    generated_filename = f"{uuid.uuid4().hex}.{extension}"

    # Store receipts in the private instance folder, not in static.
    receipt_folder = os.path.join(
        current_app.instance_path,
        "receipts"
    )

    os.makedirs(receipt_folder, exist_ok=True)

    destination = os.path.join(
        receipt_folder,
        generated_filename
    )

    file.save(destination)

    return generated_filename


def delete_receipt(filename):
    """
    Delete a previously stored receipt safely.
    """

    if not filename:
        return

    # Prevent directory traversal.
    if os.path.basename(filename) != filename:
        return

    receipt_folder = os.path.join(
        current_app.instance_path,
        "receipts"
    )

    receipt_path = os.path.join(
        receipt_folder,
        filename
    )

    if os.path.isfile(receipt_path):
        os.remove(receipt_path)
