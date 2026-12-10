"""Copy only the known full CSV member from the release archive."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile

from scripts.settings import RAW, ROOT, RESULTS, write_json

ARCHIVE = "diu-extended-mental-health.zip"
MEMBER = "diu-extended-mental-health/data/Updated Processed Diu.csv"
DOI = "https://doi.org/10.5281/zenodo.17389336"

def acquire(archive=None, destination=RAW):
    source = Path(archive) if archive else ROOT / ARCHIVE
    if source.exists():
        with ZipFile(source) as package:
            member = package.getinfo(MEMBER)
            if member.file_size > 20_000_000:
                raise ValueError("The archive's full CSV exceeds the expected size limit.")
            content = package.read(member)
        if destination.exists() and destination.read_bytes() != content:
            raise ValueError(f"The raw file at {destination} differs from the archive. Preserve it before changing sources.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.exists():
            destination.write_bytes(content)
    elif archive or not destination.exists():
        raise FileNotFoundError(f"Place {ARCHIVE} in {ROOT} or specify --archive.")
    return {"release": DOI, "license": "CC BY 4.0", "member": MEMBER,
            "sha256": hashlib.sha256(destination.read_bytes()).hexdigest()}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    metadata = acquire(parser.parse_args().archive)
    write_json(RESULTS / "data_source.json", metadata)
    print(metadata)
