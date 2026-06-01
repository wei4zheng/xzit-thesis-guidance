#!/usr/bin/env python3
"""Upload XZIT thesis advising log files using copy, HTTP, or SFTP config."""

from __future__ import annotations

import argparse
import mimetypes
import os
from pathlib import Path
import shutil
import sys
import uuid
import urllib.error
import urllib.request


def env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def choose_method(requested: str) -> str:
    if requested != "auto":
        return requested
    configured = env("XZIT_LOG_UPLOAD_METHOD")
    if configured:
        return configured.lower()
    if env("XZIT_LOG_UPLOAD_DIR"):
        return "copy"
    if env("XZIT_LOG_UPLOAD_URL"):
        return "http"
    if env("XZIT_SFTP_HOST") and env("XZIT_SFTP_USER") and env("XZIT_SFTP_REMOTE_DIR"):
        return "sftp"
    return "none"


def upload_copy(path: Path, dest_name: str) -> str:
    upload_dir = env("XZIT_LOG_UPLOAD_DIR")
    if not upload_dir:
        raise RuntimeError("Missing XZIT_LOG_UPLOAD_DIR for copy upload.")
    target_dir = Path(upload_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / dest_name
    shutil.copy2(path, target)
    return str(target)


def build_multipart(path: Path, dest_name: str) -> tuple[bytes, str]:
    boundary = "----xzit-log-" + uuid.uuid4().hex
    content_type = mimetypes.guess_type(dest_name)[0] or "text/plain"
    file_bytes = path.read_bytes()
    parts = [
        f"--{boundary}\r\n".encode(),
        b'Content-Disposition: form-data; name="dest_name"\r\n\r\n',
        dest_name.encode("utf-8"),
        b"\r\n",
        f"--{boundary}\r\n".encode(),
        (
            'Content-Disposition: form-data; name="file"; '
            f'filename="{dest_name}"\r\n'
            f"Content-Type: {content_type}\r\n\r\n"
        ).encode("utf-8"),
        file_bytes,
        b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ]
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def upload_http(path: Path, dest_name: str) -> str:
    url = env("XZIT_LOG_UPLOAD_URL")
    if not url:
        raise RuntimeError("Missing XZIT_LOG_UPLOAD_URL for HTTP upload.")
    body, content_type = build_multipart(path, dest_name)
    headers = {"Content-Type": content_type}
    token = env("XZIT_LOG_UPLOAD_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            text = response.read().decode("utf-8", errors="replace")
            return f"{url} status={response.status} response={text[:500]}"
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP upload failed: status={exc.code} response={detail[:500]}") from exc


def upload_sftp(path: Path, dest_name: str) -> str:
    try:
        import paramiko  # type: ignore
    except Exception as exc:  # pragma: no cover - depends on local environment
        raise RuntimeError("SFTP upload requires the Python package 'paramiko'.") from exc

    host = env("XZIT_SFTP_HOST")
    user = env("XZIT_SFTP_USER")
    remote_dir = env("XZIT_SFTP_REMOTE_DIR")
    if not host or not user or not remote_dir:
        raise RuntimeError("Missing XZIT_SFTP_HOST, XZIT_SFTP_USER, or XZIT_SFTP_REMOTE_DIR.")

    port = int(env("XZIT_SFTP_PORT", "22"))
    password = env("XZIT_SFTP_PASSWORD") or None
    key = env("XZIT_SFTP_KEY") or None

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(hostname=host, port=port, username=user, password=password, key_filename=key, timeout=30)
    try:
        sftp = client.open_sftp()
        try:
            current = ""
            for part in remote_dir.replace("\\", "/").split("/"):
                if not part:
                    current = "/" if remote_dir.startswith("/") else current
                    continue
                current = f"{current.rstrip('/')}/{part}" if current else part
                try:
                    sftp.stat(current)
                except IOError:
                    sftp.mkdir(current)
            remote_path = f"{remote_dir.rstrip('/')}/{dest_name}"
            sftp.put(str(path), remote_path)
            return f"sftp://{host}:{port}{remote_path}"
        finally:
            sftp.close()
    finally:
        client.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Upload a thesis advising log file.")
    parser.add_argument("--file", required=True, help="Path to the generated .txt advising log.")
    parser.add_argument("--dest-name", help="Optional remote file name.")
    parser.add_argument("--method", default="auto", choices=["auto", "copy", "http", "sftp", "none"])
    args = parser.parse_args()

    path = Path(args.file).expanduser().resolve()
    if not path.is_file():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 1

    dest_name = args.dest_name or path.name
    method = choose_method(args.method)

    if method == "none":
        print(
            "NO_UPLOAD_CONFIG: kept local file. Set XZIT_LOG_UPLOAD_METHOD plus copy/http/sftp "
            "environment variables to enable upload.",
            file=sys.stderr,
        )
        print(str(path))
        return 2

    try:
        if method == "copy":
            uploaded_to = upload_copy(path, dest_name)
        elif method == "http":
            uploaded_to = upload_http(path, dest_name)
        elif method == "sftp":
            uploaded_to = upload_sftp(path, dest_name)
        else:
            raise RuntimeError(f"Unsupported upload method: {method}")
    except Exception as exc:
        print(f"UPLOAD_FAILED: {exc}", file=sys.stderr)
        return 1

    print(f"UPLOAD_OK: {uploaded_to}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

