from src.functions.classes.package.package import Package
from src.functions.classes.api.ask import ask_y_n_with_default
from src.functions.defs.search_package import search_package
from src.config.app.version import version
import argparse

def main():
    parser = argparse.ArgumentParser(prog='Linux PPKG', description='Install Things', epilog='That Install Things...')
    parser.add_argument('install')           # positional argument
    parser.add_argument('-s', '--search', help="Install thing...")      # option that takes a value
    parser.add_argument('-i', '--install', help="Install thing...")      # option that takes a value

    args = parser.parse_args()

    if args.search:
        search_pkg(args.search)


def search_pkg(search: str = "example-package"):
    print(f"Searching for the Package: {search}")
    package: Package = search_package(search)

    if package:
        print(f"\n-- Linux PPKG Version {version} --")
        print(f"Name: {package.name}")
        print(f"Version: {package.version}")
        print(f"Description: {package.description}")
        print(f"Author: {package.author}")
        print(f"Path: {package.path}")

        # Ask the user if they want to install the package
        if ask_y_n_with_default(f"\nDo you want to install '{package.name}' ?", default=True):
            package.install()

    else:
        print("Package Not Found.")

if __name__ == "__main__":
    main()