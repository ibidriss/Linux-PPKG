from src.config.path.path import db_installed_app
from src.functions.classes.api.ver_os import os_is_windows
from src.functions.classes.api.ask import ask_y_n_with_default
import requests
import hashlib
import zipfile
import os
import json

class Package():
    def __init__(self, name: str, version: str, description: str, author: str, download_url: str, license: str, sha256: str, path: str, custom_commands: list=None, dependence: list = None):
        self.name = name
        self.version = version
        self.description = description
        self.author = author
        self.download_url = download_url
        self.license = license
        self.sha256 = sha256
        self.path = path
        self.custom_commands = custom_commands if custom_commands is not None else []


    def install(self):
        if os_is_windows():
            print("Windows is not supported for package installation.")
            return

        print(f"Downloading package '{self.name}' version '{self.version}'...")
        with requests.get(self.download_url, stream=True, timeout=10) as response:
            response.raise_for_status()
            total_size = int(response.headers.get("content-length", 0))
            downloaded = 0            
            response.raise_for_status()
            with open(f"{self.name}-{self.version}.zip", 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if not chunk:
                        continue
                    f.write(chunk)
                    downloaded += len(chunk)

                    if total_size > 0:
                        percent = (downloaded / total_size) * 100
                        print(f"Downloaded {downloaded}/{total_size} bytes ({percent:.2f}%)", end="\r")


        print("Verifying the integrity of the downloaded file...")
        # Verify the SHA256 checksum of the downloaded file
        sha256_hash = hashlib.sha256()
        with open(f"{self.name}-{self.version}.zip", 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)

        if sha256_hash.hexdigest() != self.sha256:
            if ask_y_n_with_default(f"SHA256 checksum does not match for '{self.name}-{self.version}.zip' Do you want to continue?", default=False):
                print("Continuing despite checksum mismatch.")
            else:
                print("Installation Failed...")
                return


        # Extract the downloaded zip file to the specified path
        print(f"Extracting '{self.name}-{self.version}.zip' to '{self.path}'...")
        with zipfile.ZipFile(f"{self.name}-{self.version}.zip", 'r') as zip_ref:
            zip_ref.extractall(self.path)


        print(f"Installing package '{self.name}' version '{self.version}'...")

        # Update the installed apps JSON file
        with open(db_installed_app, 'r') as f:
            installed_apps = json.load(f)

        installed_apps.append(self.get_info())

        # Write the updated installed apps back to the JSON file
        with open(db_installed_app, 'w') as f:
            json.dump(installed_apps, f)


        # Execute custom commands if any
        if ask_y_n_with_default("Do you want to execute custom commands?", default=False) and self.custom_commands:
            for command in self.custom_commands:
                os.system(command)


        print(f"Package {self.name} version {self.version} installed successfully at {self.path}.")


    def get_info(self):
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "author": self.author,
            "download_url": self.download_url,
            "license": self.license,
            "path": self.path,
            "custom_commands": self.custom_commands
        }