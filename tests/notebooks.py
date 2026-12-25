"""Run the two trusted project notebooks in-process with IPython.
Only --write updates their saved outputs. Use --public to simulate a public clone.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import subprocess
import sys

os.environ.setdefault("MPLBACKEND", "Agg")
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

ROOT = Path(__file__).resolve().parents[1]


def execute(path, write, public):
    doc = nbformat.read(path, as_version=4)
    ip = InteractiveShell.instance()
    for cell in doc.cells:
        if cell.cell_type != "code":
            continue
        with capture_output() as cap:
            res = ip.run_cell(cell.source, store_history=True, silent=False)
        res.raise_error()
        if cap.stderr:
            raise RuntimeError(cap.stderr)
        cell.execution_count = res.execution_count
        outputs = []
        for item in cap.outputs:
            outputs.append(nbformat.v4.new_output(
                "display_data", data=item.data, metadata=item.metadata))
        if cap.stdout:
            outputs.append(nbformat.v4.new_output("stream", name="stdout", text=cap.stdout))
        cell.outputs = outputs
    nbformat.validate(doc)
    env = ip.user_ns
    assert env["root"] == Path.cwd().parent
    if path.name.startswith("1_"):
        if not public and (ROOT / "data/raw/orders.csv").exists():
            assert len(env["checked"]) == 12
        else:
            assert not env["checked"]
        assert (env["bands"].orders.to_list() == [29343, 144383])
    else:
        import numpy as np
        import pandas as pd
        saved = pd.read_csv(ROOT / "outputs/experiment.csv")
        for i, key in enumerate(["orders", "conversion_pct", "frequency", "aov", "variable_cm"]):
            obs = env["contrast"](key)
            np.testing.assert_allclose(list(obs.values())[:5],
                saved.loc[i, ["control","free","delta","low","high"]].to_numpy(float), atol=1e-7)
        weekly = pd.read_csv(ROOT / "outputs/weekly.csv")
        np.testing.assert_allclose(env["weekly"], weekly[["lift_pct","lift_lo","lift_hi"]], atol=1e-7)
        assert sum("image/png" in o.get("data", {}) for cell in doc.cells
                   for o in cell.get("outputs", [])) == 2
    if write:
        nbformat.write(doc, path)
    print("PASS", path.name, "public" if public else "local", "·", res.execution_count, "cells")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--public",action="store_true")
    p.add_argument("--write",action="store_true")
    p.add_argument("--single",type=Path,help=argparse.SUPPRESS)
    args = p.parse_args()
    if args.public and args.write:
        p.error("Use --write in a checkout with the source files.")
    if args.single:
        execute(args.single, args.write, args.public)
    else:
        with TemporaryDirectory() as tmp:
            cwd = ROOT / "notebooks"
            if args.public:
                cwd = Path(tmp) / "notebooks"
                cwd.mkdir()
                (cwd.parent / "outputs").mkdir()
                shutil.copy(ROOT / "outputs/notebook_inputs.json", cwd.parent / "outputs")
            for path in sorted((ROOT / "notebooks").glob("*.ipynb")):
                subprocess.run([sys.executable, str(Path(__file__).resolve()), "--single",str(path),
                               *sys.argv[1:]],cwd=cwd,check=True)
