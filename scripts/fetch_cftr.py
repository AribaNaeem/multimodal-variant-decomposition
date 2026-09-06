from __future__ import annotations

import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

ASSETS = (
    {
        "name": "cftr_canx_scaled_averaging.xlsx",
        "url": "https://data.mendeley.com/public-files/datasets/ksfmxv8zts/files/e4ae86b6-9834-41b1-81b1-a6c7ecbd3365/file_downloaded",
    },
    {
        "name": "cftr_expanded_library_master_tables.xlsx",
        "url": "https://data.mendeley.com/public-files/datasets/ksfmxv8zts/files/56486583-0f6c-4d2e-98d1-8b7603246cc1/file_downloaded",
    },
    {
        "name": "cftr_variant_dictionary.tsv",
        "url": "https://data.mendeley.com/public-files/datasets/ksfmxv8zts/files/9ab4ff0f-9c74-4095-9efe-aeb76bc5859e/file_downloaded",
    },
)

OUTPUT_DIR = Path("data/raw/cftr")


def sha256sum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fetch(asset: dict[str, str]) -> dict[str, str | int]:
    target = OUTPUT_DIR / asset["name"]

    if not target.exists():
        temp = target.with_name(f"{target.name}.part")
        request = Request(asset["url"], headers={"User-Agent": "b50-data-fetch/0.1"})

        print(f"downloading: {asset['name']}")
        with urlopen(request, timeout=180) as response, temp.open("wb") as handle:
            while chunk := response.read(1024 * 1024):
                handle.write(chunk)
        temp.replace(target)

    return {
        "name": asset["name"],
        "download_url": asset["url"],
        "bytes": target.stat().st_size,
        "sha256": sha256sum(target),
    }


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {
        "dataset_doi": "10.17632/ksfmxv8zts.1",
        "dataset_version": 1,
        "files": [fetch(asset) for asset in ASSETS],
    }

    output = OUTPUT_DIR / "cftr_download_manifest.json"
    output.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
