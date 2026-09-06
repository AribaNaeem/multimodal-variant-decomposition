from __future__ import annotations

import hashlib
from pathlib import Path
from urllib.request import Request, urlopen

ASSETS = (
    {
        "name": "v2R_bc_var_consensus_annot.csv.gz",
        "url": "https://zenodo.org/api/records/14216036/files/v2R_bc_var_consensus_annot.csv.gz/content",
        "md5": "d898802051613cd1df3c3970b6561de1",
    },
    {
        "name": "v2R_all_exp_all_reps_com_and_norm.xlsx",
        "url": "https://zenodo.org/api/records/14216036/files/v2R_all_exp_all_reps_com_and_norm.xlsx/content",
        "md5": "3bfbfd539c749c560e52395c5c6014b3",
    },
    {
        "name": "v2R_dGpreds.xlsx",
        "url": "https://zenodo.org/api/records/14216036/files/v2R_dGpreds.xlsx/content",
        "md5": "a9ffdec1a0cc1cb901e857b1c8c1d5e3",
    },
)

OUTPUT_DIR = Path("data/raw/v2r")


def md5sum(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fetch(asset: dict[str, str]) -> None:
    target = OUTPUT_DIR / asset["name"]
    expected = asset["md5"]

    if target.exists() and md5sum(target) == expected:
        print(f"verified existing: {target}")
        return

    temp = target.with_name(f"{target.name}.part")
    request = Request(asset["url"], headers={"User-Agent": "b50-data-fetch/0.1"})

    print(f"downloading: {asset['name']}")
    with urlopen(request, timeout=120) as response, temp.open("wb") as handle:
        while chunk := response.read(1024 * 1024):
            handle.write(chunk)

    observed = md5sum(temp)
    if observed != expected:
        temp.unlink(missing_ok=True)
        raise RuntimeError(
            f"checksum failure for {asset['name']}: expected {expected}, got {observed}"
        )

    temp.replace(target)
    print(f"verified download: {target}")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for asset in ASSETS:
        fetch(asset)


if __name__ == "__main__":
    main()
