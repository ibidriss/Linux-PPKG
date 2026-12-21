import json
import os
from src.functions.classes.package.package import Package
from src.config.path.path import db_repo

def search_package(package_name: str):
    """
    Search Package in the repo file and return the package information if found.
    """
    for file in os.listdir(db_repo):
        if file.endswith(".json"):
            with open(os.path.join(db_repo, file), 'r') as f:
                package_data = json.load(f)
                for package in package_data:
                    if package["name"] == package_name:
                        return Package(**package)
    
    return None