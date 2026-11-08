import csv
import hashlib
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SOURCE_TABLE = ROOT / "data" / "dataset_sources.tsv"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class DatasetSourceTests(unittest.TestCase):
    def test_source_table_covers_every_released_benchmark(self):
        with SOURCE_TABLE.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))

        self.assertEqual(len(rows), 8)
        registered = {Path(row["released_file"]).name for row in rows}
        released = {path.name for path in (ROOT / "data" / "benchmarks").glob("*.fasta")}
        self.assertEqual(registered, released)

    def test_counts_and_hashes_match_released_files(self):
        with SOURCE_TABLE.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))

        for row in rows:
            path = ROOT / row["released_file"]
            self.assertTrue(path.is_file(), row["dataset"])
            headers = [
                line.strip()
                for line in path.read_text(encoding="utf-8").splitlines()
                if line.startswith(">")
            ]
            train_n = sum(header.endswith("|training") for header in headers)
            test_n = sum(header.endswith("|testing") for header in headers)
            self.assertEqual(train_n, int(row["train_n"]), row["dataset"])
            self.assertEqual(test_n, int(row["test_n"]), row["dataset"])
            self.assertEqual(train_n + test_n, len(headers), row["dataset"])
            self.assertEqual(sha256(path), row["sha256"], row["dataset"])


if __name__ == "__main__":
    unittest.main()
