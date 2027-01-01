from imports import *
from engine import panel, evaluate
from werkzeug.datastructures import FileStorage


def check(paths):
    t, _ = read([FileStorage(open(p, "rb"), filename=p.name) for p in paths])
    errors, _, _ = validate(t)
    if not errors and len(t) == 7 and len(t["promotions"]):
        evaluate(*panel(t))
    return errors


if __name__ == "__main__":
    for p in sorted(Path("test_files").glob("*/*")):
        if p.parent.name[:2] in ["01", "02", "03", "04", "05"] and p.suffix in [
            ".csv",
            ".xlsx",
        ]:
            try:
                print(p.name, check([p]), flush=True)
            except Exception as e:
                print(p.name, "EXCEPTION", repr(e), flush=True)
