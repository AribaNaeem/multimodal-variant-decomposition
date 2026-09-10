import shutil
from pathlib import Path

bundle_dir = Path("b50_complete_bundle")
if bundle_dir.exists():
    shutil.rmtree(bundle_dir)
bundle_dir.mkdir(exist_ok=True)

# Copy results, data, and source files if they exist
for folder in ["publication_package", "results", "data", "b50"]:
    if Path(folder).exists():
        shutil.copytree(folder, bundle_dir / folder, dirs_exist_ok=True)

for py_file in Path(".").glob("*.py"):
    if py_file.name != "make_complete_bundle.py":
        shutil.copy(py_file, bundle_dir / py_file.name)

shutil.make_archive("b50_complete_project_bundle", "zip", bundle_dir)
print("Successfully generated b50_complete_project_bundle.zip!")
