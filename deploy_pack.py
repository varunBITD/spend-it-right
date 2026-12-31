"""Pack the database and model for hosting. Run from the project folder in Codespaces."""
import shutil
import sqlite3
import tarfile
from importlib.metadata import version
from pathlib import Path

DB = Path("backend/data/spend_it_right_youniverse.db")
MODEL = Path("backend/models/influencer_intel.pkl")
out = Path("deploy_tmp")
shutil.rmtree(out, ignore_errors=True)
(out / "data").mkdir(parents=True)
(out / "models").mkdir()

copy = out / "data" / DB.name
src, dst = sqlite3.connect(DB), sqlite3.connect(copy)
src.backup(dst)
tables = [r[0] for r in dst.execute("select name from sqlite_master where type='table'")]
# hide creator identities in the public copy
cols = [r[1] for r in dst.execute("pragma table_info(creators)")]
for col in ("username", "display_name", "platform_id"):
    if col in cols:
        dst.execute(f"update creators set {col} = 'Creator_' || id")
# old plans may mention names in their text
for t in tables:
    if "plan" in t or "allocation" in t:
        dst.execute(f"delete from {t}")
dst.commit()
dst.execute("vacuum")
dst.close()
src.close()
shutil.copy(MODEL, out / "models" / MODEL.name)

with tarfile.open("appdata.tar.gz", "w:gz") as tar:
    tar.add(out / "data", "data")
    tar.add(out / "models", "models")
shutil.rmtree(out)

# pin the exact versions that trained the model
names = [line.split(">")[0].split("=")[0].strip()
         for line in Path("backend/requirements.txt").read_text().splitlines()
         if line.strip() and not line.startswith("#")]
pins = [f"{n}=={version(n)}" for n in names + ["lightgbm"]]
Path("backend/requirements.deploy.txt").write_text("\n".join(pins) + "\n")
print("Made appdata.tar.gz", round(Path("appdata.tar.gz").stat().st_size / 1e6), "MB")
