"""Verify committed outputs. With --write, refresh deterministic files."""
from pathlib import Path
import csv
from io import StringIO
import sys
from setwalk import experiment


def export(name, data):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=data[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    path = Path(__file__).parent / "results" / name
    if sys.argv[1:] == ["--write"]:
        path.write_text(out.getvalue(), encoding="utf-8")
    if path.read_text(encoding="utf-8") != out.getvalue():
        raise SystemExit("output mismatch in " + name)
    print("verified",name,len(data),"cases")


export("main.csv",[experiment(9,d) for d in (4032,4096,4160)])
export("sweep.csv",[experiment(n,step*64,8) for n in (8,9,12,13,16,17,33,65)
                    for step in range(1,129)])
