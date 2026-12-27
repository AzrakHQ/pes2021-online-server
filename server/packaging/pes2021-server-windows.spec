# PyInstaller recipe of the Windows program (packaging/build-windows.bat). The folder list matches build.sh.
import os, sys
from PyInstaller.utils.hooks import collect_submodules
root = os.path.dirname(SPECPATH)
skip = ("_codecs_cn _codecs_hk _codecs_iso2022 _codecs_jp _codecs_kr _codecs_tw _multibytecodec decimal _decimal "
        "_pydecimal multiprocessing _multiprocessing readline lzma _lzma bz2 _bz2 tkinter").split()
sys.path.insert(0, root)
a = Analysis([os.path.join(SPECPATH, "pes2021-server.py")], pathex=[root], hiddenimports=collect_submodules("pesserver"),
             datas=[(os.path.join(root, "pesserver", "web"), "pesserver/web"),
                    (os.path.join(root, "pesserver", "schemas.json"), "pesserver"),
                    (os.path.join(root, "pesserver", "team_list.json"), "pesserver"),
                    (os.path.join(root, "mod", "dinput8.dll"), "mod"),
                    (os.path.join(root, "mod", "minhook", "LICENSE.txt"), "mod")], excludes=skip)
# UTF-8 mode: the server reads and writes its files as UTF-8 without saying so each time, as on Linux
exe = EXE(PYZ(a.pure), a.scripts, a.binaries, a.datas, [("X utf8=1", None, "OPTION")],
          name="pes2021-server", console=True, upx=False)
