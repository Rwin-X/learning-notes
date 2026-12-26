"""Verify the interpreter, the virtual environment and installed packages."""
import sys
from importlib.metadata import PackageNotFoundError, version

PACKAGES = ["aiogram", "pydantic-settings", "pytest"]


def main() -> None:
    print("Python:", sys.version.split()[0])
    print("Virtual env active:", sys.prefix != sys.base_prefix)
    for name in PACKAGES:
        try:
            print(f"{name}: {version(name)}")
        except PackageNotFoundError:
            print(f"{name}: NOT INSTALLED")


if __name__ == "__main__":
    main()
