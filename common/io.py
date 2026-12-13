import csv
import json
import os
import platform
import sys
import time


def write_csv(path, rows, header):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow(r)


def write_meta(outdir, extra):
    import numpy, scipy, matplotlib, numba
    meta = dict(created_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), python=sys.version.split()[0],
                numpy=numpy.__version__, scipy=scipy.__version__, matplotlib=matplotlib.__version__,
                numba=numba.__version__, platform=platform.platform())
    meta.update(extra)
    with open(os.path.join(outdir, "run_meta.json"), "w") as f:
        json.dump(meta, f, indent=2, default=str)


def repo_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
