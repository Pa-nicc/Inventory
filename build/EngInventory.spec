# PyInstaller spec: folder mode (not --onefile), as the project requires.
from pathlib import Path

ROOT = Path(SPECPATH).parent

a = Analysis(
    [str(ROOT / "run_app.py")],
    pathex=[str(ROOT)],
    datas=[(str(ROOT / "src" / "db" / "schema.sql"), "src/db")],
    hiddenimports=[],
    excludes=["tkinter"],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="EngInventory",
    console=False,          # set to False after you confirm it works
)
coll = COLLECT(exe, a.binaries, a.datas, name="EngInventory")