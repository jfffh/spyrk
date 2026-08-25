from pathlib import Path
from dataclasses import dataclass, field

def scrape_files(directory_path:str, excluded_extensions:set[str] = set(), excluded_files:set[str] = set(), excluded_directories:set[str] = set()):
    excluded_files = {Path(path) for path in excluded_files}
    excluded_directories = {Path(path) for path in excluded_directories}

    root_directory = Path(directory_path)

    def process_directory(directory:Path):
        relative_directory = directory.relative_to(root_directory)
        if relative_directory in excluded_directories:
            return [], False
        
        scraped_paths = []
        whole_scrape = True
        for path in directory.iterdir():
            relative_path = path.relative_to(root_directory)
            if path.is_dir():
                sub_directory_scraped_paths, sub_directoy_whole_scrape = process_directory(path)
                if sub_directoy_whole_scrape:
                    scraped_paths.append(relative_path)
                else:
                    scraped_paths.extend(sub_directory_scraped_paths)
                    whole_scrape = False
            elif path.is_file():
                if path.suffix.lower() in excluded_extensions:
                    whole_scrape = False
                    continue
                if path in excluded_files:
                    whole_scrape = False
                    continue
                scraped_paths.append(relative_path)
        if whole_scrape:
            return [directory], whole_scrape
        else:
            return scraped_paths, whole_scrape

    return process_directory(root_directory)[0]

@dataclass
class Scraper:
    directory_path:str
    excluded_extensions:set[str] = field(default_factory=set)
    excluded_files:set[str] = field(default_factory=set)
    excluded_directories:set[str] = field(default_factory=set)

    def run(self):
        return scrape_files(**self.__dict__)
