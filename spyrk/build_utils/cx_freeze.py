import platform
import sys
import subprocess
from pathlib import Path
from .utils import Scraper
from cx_Freeze import setup

def build(source_file_path:str, app_name:str, build_options:dict = {}, scraper:Scraper|None = None):
    os = "mac" if (_ := platform.system().lower()) == "darwin" else _

    if scraper != None:
        scraper.excluded_extensions.update({".py", ".pyc", ".pyo", ".pyd"})
        files = scraper.run()
        files = [(str(file), str(file)) for file in files]
        if "include_files" not in build_options:
            build_options["include_files"] = []
        build_options["include_files"].extend(files)

    setup_options = {}
    
    if os == "mac":
        sys.argv.append("bdist_mac")
        
        setup_options["bdist_mac"] = {
            "bundle_name": app_name
        }
        setup_options["build"] = {
            "build_base": "dist/" + os
        }

    else:
        sys.argv.append("build")
        build_options["build_exe"] = "dist/" + os

    setup_options["build_exe"] = build_options

    setup(
        name=app_name,
        options=setup_options,
        executables=[{"script":source_file_path, "base":"gui"}]
    )