#!/usr/bin/env python3
"""Generate one image through an OpenAI-compatible HTTP endpoint.

# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
# How to run: python generate_image.py --prompt-file prompt.txt --out image.png
"""

from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass
import json
import os
from pathlib import Path
import time
from typing import Final, TypeAlias, assert_never
from urllib import error, request


JsonValue: TypeAlias = None | bool | int | float | str | list["JsonValue"] | dict[str, "JsonValue"]
SUPPORTED_ENV_KEYS: Final = ("OPENAI_API_KEY", "OPENAI_BASE_URL", "IMAGE_MODEL")
RETRYABLE_STATUS_CODES: Final = frozenset({429, 502, 503, 504})
MAX_ERROR_BODY_LENGTH: Final = 1000
IMAGE_SIGNATURES: Final = (b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"GIF87a", b"GIF89a")


class ImageGenerationError(RuntimeError):
    """Raised when the image endpoint cannot produce a valid image."""


@dataclass(frozen=True, slots=True)
class ImageConfig:
    """Resolved credentials and model settings for one generation request."""

    api_key: str
    base_url: str
    model: str


def _read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        key = key.lstrip("\ufeff").strip()
        if separator and key in SUPPORTED_ENV_KEYS:
            values[key] = value.strip().strip('"').strip("'")
    return values


def load_config(env_file: Path | None = None) -> ImageConfig:
    """Resolve process environment first, then fill missing values from disk."""

    file_values = _read_env_file(env_file or Path.home() / ".codex" / "secrets" / "image_api.env")
    resolved = {
        key: os.environ.get(key) or file_values.get(key, "")
        for key in SUPPORTED_ENV_KEYS
    }
    missing = [key for key in ("OPENAI_API_KEY", "OPENAI_BASE_URL") if not resolved[key]]
    if missing:
        names = ", ".join(missing)
        raise ImageGenerationError(f"Missing required image API setting(s): {names}")
    return ImageConfig(
        api_key=resolved["OPENAI_API_KEY"],
        base_url=resolved["OPENAI_BASE_URL"].rstrip("/"),
        model=resolved["IMAGE_MODEL"] or "gpt-image-2",
    )


def _decode_base64(value: str) -> bytes | None:
    candidate = value.split(",", 1)[1] if value.startswith("data:image/") else value
    if len(candidate) < 16:
        return None
    try:
        decoded = base64.b64decode(candidate, validate=True)
    except (ValueError, base64.binascii.Error):
        return None
    return decoded if _is_image_bytes(decoded) else None


def _is_image_bytes(value: bytes) -> bool:
    if value.startswith(IMAGE_SIGNATURES):
        return True
    return value.startswith(b"RIFF") and value[8:12] == b"WEBP"


def _extract_image(value: JsonValue, field_name: str | None = None) -> bytes | str | None:
    match value:
        case str():
            decoded = _decode_base64(value)
            if decoded is not None:
                return decoded
            if field_name == "url" and value.startswith(("http://", "https://")):
                return value
            return None
        case list():
            for item in value:
                found = _extract_image(item, field_name)
                if found is not None:
                    return found
            return None
        case dict():
            for key in ("b64_json", "image_base64", "base64", "image", "result", "data", "url"):
                if key in value:
                    found = _extract_image(value[key], key)
                    if found is not None:
                        return found
            return None
        case None | bool() | int() | float():
            return None
        case unreachable:
            assert_never(unreachable)


def _error_detail(body: bytes) -> str:
    detail = body[:MAX_ERROR_BODY_LENGTH].decode("utf-8", errors="replace").strip()
    return detail or "empty response body"


def _request_json(
    *,
    endpoint: str,
    api_key: str,
    payload: dict[str, JsonValue],
    timeout: float,
    retries: int,
    retry_delay: float,
) -> JsonValue:
    body = json.dumps(payload).encode("utf-8")
    total_attempts = retries + 1
    for attempt in range(total_attempts):
        req = request.Request(
            endpoint,
            data=body,
            method="POST",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        try:
            with request.urlopen(req, timeout=timeout) as response:
                raw_response = response.read()
            try:
                parsed = json.loads(raw_response.decode("utf-8"))
            except json.JSONDecodeError as exc:
                raise ImageGenerationError("Image API returned invalid JSON") from exc
            return parsed
        except error.HTTPError as exc:
            body_text = exc.read(MAX_ERROR_BODY_LENGTH)
            if exc.code in RETRYABLE_STATUS_CODES and attempt < retries:
                time.sleep(retry_delay)
                continue
            raise ImageGenerationError(
                f"Image API returned HTTP {exc.code}: {_error_detail(body_text)}"
            ) from exc
        except (error.URLError, TimeoutError) as exc:
            if attempt < retries:
                time.sleep(retry_delay)
                continue
            raise ImageGenerationError(f"Image API request failed: {exc}") from exc
    raise ImageGenerationError("Image API request exhausted its retry budget")


def _download_image(url: str, *, timeout: float) -> bytes:
    req = request.Request(url, headers={"Accept": "image/*"})
    try:
        with request.urlopen(req, timeout=timeout) as response:
            image = response.read()
    except (error.HTTPError, error.URLError, TimeoutError) as exc:
        raise ImageGenerationError(f"Image URL download failed: {exc}") from exc
    if not _is_image_bytes(image):
        raise ImageGenerationError("Image URL returned bytes with an unknown image format")
    return image


def generate_image(
    *,
    api_key: str,
    base_url: str,
    model: str,
    prompt: str,
    size: str,
    quality: str,
    output_format: str,
    output_path: Path,
    overwrite: bool = False,
    timeout: float = 240.0,
    retries: int = 1,
    retry_delay: float = 2.0,
) -> Path:
    """Generate one image and atomically write the validated response."""

    if output_path.exists() and not overwrite:
        raise ImageGenerationError(f"Output already exists: {output_path} (use --force to overwrite)")
    payload: dict[str, JsonValue] = {
        "model": model,
        "prompt": prompt,
        "size": size,
        "quality": quality,
        "output_format": output_format,
    }
    response = _request_json(
        endpoint=f"{base_url.rstrip('/')}/images/generations",
        api_key=api_key,
        payload=payload,
        timeout=timeout,
        retries=retries,
        retry_delay=retry_delay,
    )
    image_reference = _extract_image(response)
    if image_reference is None:
        raise ImageGenerationError("No image payload found in the image API response")
    image = _download_image(image_reference, timeout=timeout) if isinstance(image_reference, str) else image_reference
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_name(f".{output_path.name}.tmp")
    try:
        temporary_path.write_bytes(image)
        temporary_path.replace(output_path)
    except OSError as exc:
        raise ImageGenerationError(f"Unable to write image output: {output_path}") from exc
    finally:
        temporary_path.unlink(missing_ok=True)
    return output_path


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate one image through a raw HTTP API request")
    prompt_group = parser.add_mutually_exclusive_group(required=True)
    prompt_group.add_argument("--prompt")
    prompt_group.add_argument("--prompt-file")
    parser.add_argument("--model")
    parser.add_argument("--size", default="1024x1024")
    parser.add_argument("--quality", default="high")
    parser.add_argument("--output-format", default="png")
    parser.add_argument("--out", type=Path, default=Path("output/imagegen/output.png"))
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--timeout", type=float, default=240.0)
    parser.add_argument("--retries", type=int, default=1)
    parser.add_argument("--retry-delay", type=float, default=2.0)
    return parser


def main() -> int:
    """Run the command-line interface and report actionable errors."""

    args = _build_parser().parse_args()
    try:
        config = load_config()
        prompt = Path(args.prompt_file).read_text(encoding="utf-8") if args.prompt_file else args.prompt
        if not prompt or not prompt.strip():
            raise ImageGenerationError("Prompt must not be empty")
        if args.retries < 0:
            raise ImageGenerationError("--retries must be zero or greater")
        output_path = args.out
        if output_path.exists() and not args.force:
            raise ImageGenerationError(f"Output already exists: {output_path} (use --force to overwrite)")
        result = generate_image(
            api_key=config.api_key,
            base_url=config.base_url,
            model=args.model or config.model,
            prompt=prompt.strip(),
            size=args.size,
            quality=args.quality,
            output_format=args.output_format,
            output_path=output_path,
            overwrite=args.force,
            timeout=args.timeout,
            retries=args.retries,
            retry_delay=args.retry_delay,
        )
    except (ImageGenerationError, OSError) as exc:
        print(f"Error: {exc}")
        return 1
    print(f"Wrote {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
