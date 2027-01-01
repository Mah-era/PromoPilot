from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

project = Path(__file__).resolve().parent
release_dir = project.parent / "releases"
release_dir.mkdir(exist_ok=True)
for name, folder in [("Source", project), ("Test_Files", project / "test_files")]:
    target = release_dir / ("PromoPilot_" + name + ".zip")
    with ZipFile(target, "w", ZIP_DEFLATED, compresslevel=5) as z:
        for p in sorted(folder.rglob("*")):
            rel = p.relative_to(project)
            if not p.is_file() or any(
                i in rel.parts
                for i in [
                    ".git",
                    ".idea",
                    ".vscode",
                    ".venv",
                    "__pycache__",
                    ".ruff_cache",
                    ".pytest_cache",
                    ".coverage",
                    ".DS_Store",
                    ".env",
                ]
            ):
                continue
            if rel.parts[0] == "data" and rel.parts[1] != "demo":
                continue
            if rel.parts[0] == "exports" and p.name != ".gitkeep":
                continue
            if p.name.startswith(".env.") and p.name != ".env.example":
                continue
            if p.suffix in [".db", ".pyc", ".log", ".zip"]:
                continue
            z.write(p, p.relative_to(folder.parent))
    with ZipFile(target) as z:
        assert z.testzip() is None
        print(target, len(z.namelist()), target.stat().st_size)
