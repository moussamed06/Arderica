"""Makes the small copy of a model that the "Open an example" buttons download.
python examples/make.py path/to/NORNE_ATW2013 norne NORNE --steps 24"""
import argparse, gzip, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); from arderica import page
a = argparse.ArgumentParser(); a.add_argument("case"); a.add_argument("folder"); a.add_argument("name"); a.add_argument("--steps", type=int, default=24); a = a.parse_args()
to = HERE / a.folder; to.mkdir(exist_ok=True)
for e, b in page.pack(a.case, a.steps).items():
    z = gzip.compress(b, 9, mtime=0); (to / f"{a.name}.{e}.gz").write_bytes(z); print(f"{a.name}.{e}", f"{len(b) / 1e6:.2f} MB, sent as {len(z) / 1e6:.2f} MB")
