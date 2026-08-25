from enum import Enum, auto
from . import cx_freeze
from . import pyinstaller
from . import utils

class BuildType(Enum):
    CX_FREEZE = auto()
    PYINSTALLER = auto()

def build(build_type:BuildType, source_file_path:str, app_name:str, modules:list = [], scraper:utils.Scraper|None = None):
    if build_type == BuildType.CX_FREEZE:
        options = {
            "includes":modules
        }
        cx_freeze.build(source_file_path, app_name, options, scraper)
    elif build_type == BuildType.PYINSTALLER:
        flags = [("--hidden-import", module) for module in modules]
        flags.append(("--onedir",))
        flags.append(("--windowed",))
        pyinstaller.build(source_file_path, app_name, flags, scraper)