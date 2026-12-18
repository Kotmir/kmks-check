# PyInstaller spec: pyinstaller kotmir_checker.spec
import os
extra = [("webhook.local.json", ".")] if os.path.exists("webhook.local.json") else []
admin = os.environ.get("KM_ADMIN") == "1"   # optional: ask for admin rights (Prefetch / USB history)

a = Analysis(
    ["main.py"],
    pathex=["."],
    datas=[("icon.ico", "."), ("locales", "locales"), ("rules", "rules"), ("examples", "examples")] + extra,
    hiddenimports=["psutil", "yara", "rarfile", "py7zr", "winreg",
                   "scanners.minecraft", "scanners.archives", "scanners.browsers",
                   "scanners.processes", "scanners.events", "scanners.accounts"],
    excludes=["tkinter", "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtWebEngineCore",
              "PySide6.Qt3DCore", "PySide6.QtMultimedia", "PySide6.QtCharts"],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name="KotMirChecker" + ("-admin" if admin else ""),
    console=False, upx=False, uac_admin=admin, icon="icon.ico",
)
