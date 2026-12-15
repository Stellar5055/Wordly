a = Analysis(
    ["wordly.py"],
    pathex=[],
    binaries=[],
    datas=[("data/answers.txt", "data"), ("data/allowed.txt", "data")],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="wordly",
    console=True,
    icon="assets/icon.ico",
    onefile=True,
)