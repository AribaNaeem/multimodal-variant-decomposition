import shutil
from pathlib import Path

# Define the root name for your clean master directory
flat_dir = Path("b50_publication_ready_master")
if flat_dir.exists():
    shutil.rmtree(flat_dir)

# Create clean parent directories
(flat_dir / "data").mkdir(parents=True, exist_ok=True)
(flat_dir / "results" / "tables").mkdir(parents=True, exist_ok=True)
(flat_dir / "results" / "figures").mkdir(parents=True, exist_ok=True)
(flat_dir / "scripts").mkdir(parents=True, exist_ok=True)

# 1. Gather and copy unique data files
for p in Path(".").rglob("*.csv"):
    if any(k in p.name for k in ["intervals", "audit", "holdout", "baseline", "comparison", "sensitivity"]):
        dest = flat_dir / "results" / "tables" / p.name
        if not dest.exists():
            shutil.copy(p, dest)

# 2. Gather and copy unique plot figures (ignoring UI artifacts)
for p in Path(".").rglob("*.png"):
    if not p.name.startswith("input_file"):
        dest = flat_dir / "results" / "figures" / p.name
        if not dest.exists():
            shutil.copy(p, dest)

# 3. Gather and copy all Python source scripts
for p in Path(".").glob("*.py"):
    if p.name not in ["clean_project_structure.py", "make_complete_bundle.py"]:
        shutil.copy(p, flat_dir / "scripts" / p.name)

if Path("b50").exists():
    for p in Path("b50").glob("*.py"):
        shutil.copy(p, flat_dir / "scripts" / p.name)

# Create the final flat zip archive
shutil.make_archive("b50_publication_ready_master", "zip", flat_dir)
print("Successfully rearranged and flattened project directory into: b50_publication_ready_master/")
