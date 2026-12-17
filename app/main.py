"""Application entry point.

Run it from the project root:
    python -m app.main

For now it only proves the project structure works.
In Phase 3 it will start the HTTP server.
"""

from app import APP_NAME, __version__


def main() -> None:
    print(f"{APP_NAME} v{__version__}")
    print("Project structure is working.")


if __name__ == "__main__":
    main()
