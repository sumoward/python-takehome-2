"""Run the Tic-Tac-Toe API application.

This script starts the FastAPI application and automatically opens the API documentation
in the default web browser.
"""

import sys
import time
import webbrowser
from pathlib import Path
from threading import Timer

import uvicorn


def open_browser(url: str, delay: float = 1.5) -> None:
    """Open the browser after a delay to ensure the server is ready.

    Args:
        url: The URL to open
        delay: Delay in seconds before opening the browser
    """
    def _open():
        print(f"\nOpening browser at {url}")
        webbrowser.open(url)

    Timer(delay, _open).start()


def main() -> None:
    """Run the application with uvicorn."""
    # Configuration
    host = "127.0.0.1"
    port = 8000
    docs_url = f"http://{host}:{port}/docs"

    print("=" * 60)
    print("Starting Tic-Tac-Toe API Server")
    print("=" * 60)
    print(f"Server: http://{host}:{port}")
    print(f"API Docs: {docs_url}")
    print(f"Web UI: http://{host}:{port}/")
    print("=" * 60)
    print("\nStarting server...\n")

    # Open browser automatically
    open_browser(docs_url)

    # Run the server
    try:
        uvicorn.run(
            "src.main:app",
            host=host,
            port=port,
            reload=True,
            log_level="info",
        )
    except KeyboardInterrupt:
        print("\n\nServer stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"\nError starting server: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
