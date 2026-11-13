"""Start the API + web UI.

Usage: python -I scripts/serve.py [--host 127.0.0.1] [--port 8000]
Then open http://127.0.0.1:8000  (API docs: http://127.0.0.1:8000/docs)

The default host only accepts connections from this computer. Use --host 0.0.0.0
to let colleagues on the network connect: there is no login, so only do that on
a trusted network.
"""
import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import uvicorn

ap = argparse.ArgumentParser()
ap.add_argument("--host", default="127.0.0.1")
ap.add_argument("--port", type=int, default=8888)
args = ap.parse_args()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
from rag.api import app  # noqa: E402  (after sys.path setup)

uvicorn.run(app, host=args.host, port=args.port)
