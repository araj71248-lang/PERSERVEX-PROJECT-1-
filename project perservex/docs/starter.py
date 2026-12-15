"""CSV loader only; implement methodology yourself. Python 3.10+, standard library."""
import csv
from pathlib import Path
def read_rows(filename):
    root=Path(__file__).resolve().parent / "data"
    path=(root/filename).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Outside data directory")
    with path.open(newline="") as f:
        return list(csv.DictReader(f))

def analyze(rows, assumptions):
    raise NotImplementedError("Implement METHODOLOGY.md without look-ahead bias")
