import platform
import sys
import subprocess
from pathlib import Path
from .utils import Scraper

def build(source_file_path:str, app_name:str, additional_flags:list[tuple] = [], scraper:Scraper|None = None):
    os = "mac" if (_ := platform.system().lower()) == "darwin" else _

    command = [
        sys.executable, "-m", "PyInstaller", source_file_path,
        "--noconfirm", 
        "--name", app_name,
        "--distpath", "dist/" + os
    ]

    for flag in additional_flags:
        command.extend(flag)

    if scraper != None:
        scraper.excluded_extensions.update({".py", ".pyc", ".pyo", ".pyd"})
        files = scraper.run()
        directory = Path(scraper.directory_path)
        files = [(str(file), str(directory / file)) for file in files]
        separator = ";" if os == "windows" else ":"
        for source, destination in files:
            command.append("--add-data")
            command.append(str(source) + separator + str(destination))

    # print(command)
    subprocess.run(command)