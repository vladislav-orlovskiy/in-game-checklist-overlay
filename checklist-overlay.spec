# PyInstaller spec. Build with:  uv run pyinstaller checklist-overlay.spec
# Nothing here is Windows-specific, so the same spec can build on Linux or macOS
# later. Windows is the only supported platform for now.

a = Analysis(
    ["src/checklist_overlay/__main__.py"],
    pathex=["src"],
    datas=[("assets/resources.rcc", "assets")],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    exclude_binaries=True,
    name="ChecklistOverlay",
    console=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="ChecklistOverlay")
