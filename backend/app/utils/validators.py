from __future__ import annotations

import re

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
URL_REGEX = re.compile(
    r"^(https?://)?"
    r"(([a-zA-Z0-9\-]+\.)+[a-zA-Z]{2,})"
    r"(:\d+)?"
    r"(/[^\s]*)?$"
)


def is_valid_email(email: str) -> bool:
    """Return True if *email* matches a basic email pattern."""
    return bool(EMAIL_REGEX.match(email.strip()))


def is_valid_url(url: str) -> bool:
    """Return True if *url* looks like a valid HTTP/HTTPS URL."""
    return bool(URL_REGEX.match(url.strip()))


def sanitize_filename(filename: str) -> str:
    """Remove directory traversal characters and limit length."""
    # Strip path separators
    cleaned = re.sub(r"[/\\]", "_", filename)
    # Allow only safe characters
    cleaned = re.sub(r"[^\w.\-]", "_", cleaned)
    return cleaned[:255]


def is_allowed_resume_extension(filename: str) -> bool:
    """Return True if the file extension is an accepted resume format."""
    allowed = {".pdf", ".docx", ".doc", ".txt", ".rtf"}
    suffix = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return suffix in allowed


def clamp(value: float, minimum: float, maximum: float) -> float:
    """Clamp *value* between *minimum* and *maximum*."""
    return max(minimum, min(maximum, value))
