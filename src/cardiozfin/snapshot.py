"""Download and checksum a sequential snapshot of configured ZFIN reports."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


USER_AGENT = "cardiozfin-evidence/0.1.0 (reproducible research snapshot)"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_reports(config_path: Path) -> list[dict[str, str]]:
    with config_path.open(encoding="utf-8") as handle:
        reports = json.load(handle)
    if not isinstance(reports, list) or not reports:
        raise ValueError("The report configuration must be a non-empty list.")
    required = {"name", "filename", "url", "description"}
    for report in reports:
        if not required.issubset(report):
            missing = sorted(required.difference(report))
            raise ValueError(f"Report configuration is missing fields: {missing}")
        if not report["url"].startswith("https://zfin.org/"):
            raise ValueError(f"Report URL is outside the approved ZFIN host: {report['url']}")
    return reports


def download_report(url: str, destination: Path, retries: int) -> dict[str, str | int]:
    temporary = destination.with_suffix(destination.suffix + ".part")
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            request = Request(url, headers={"User-Agent": USER_AGENT})
            with urlopen(request, timeout=120) as response, temporary.open("wb") as output:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    output.write(chunk)
            temporary.replace(destination)
            return {
                "bytes": destination.stat().st_size,
                "sha256": sha256_file(destination),
                "status": "downloaded",
            }
        except (HTTPError, URLError, OSError) as error:
            last_error = error
            if attempt < retries:
                time.sleep(2**attempt)
    raise RuntimeError(f"Could not download {url}: {last_error}")


def snapshot(
    config_path: Path,
    output_dir: Path,
    manifest_path: Path,
    force: bool = False,
    retries: int = 2,
) -> dict[str, object]:
    reports = load_reports(config_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, object] = {
        "schema_version": "1.0",
        "source": "ZFIN",
        "retrieved_at_utc": utc_now(),
        "config": str(config_path),
        "reports": [],
    }
    report_records: list[dict[str, object]] = []
    for report in reports:
        destination = output_dir / report["filename"]
        if destination.exists() and not force:
            result: dict[str, str | int] = {
                "bytes": destination.stat().st_size,
                "sha256": sha256_file(destination),
                "status": "existing",
            }
        else:
            result = download_report(report["url"], destination, retries)
        report_records.append({**report, **result})
    manifest["reports"] = report_records
    temporary_manifest = manifest_path.with_suffix(manifest_path.suffix + ".part")
    with temporary_manifest.open("w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2, sort_keys=True)
        handle.write("\n")
    temporary_manifest.replace(manifest_path)
    return manifest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--retries", type=int, default=2)
    return parser


def main() -> int:
    arguments = build_parser().parse_args()
    if arguments.retries < 0:
        raise SystemExit("--retries must be non-negative")
    manifest = snapshot(
        config_path=arguments.config,
        output_dir=arguments.output,
        manifest_path=arguments.manifest,
        force=arguments.force,
        retries=arguments.retries,
    )
    for report in manifest["reports"]:
        print(f"{report['status']}: {report['filename']} ({report['bytes']} bytes, {report['sha256']})")
    print(f"manifest: {arguments.manifest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
