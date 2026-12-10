"""Launch from the repository root using the active interpreter. No installation."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('mode', choices=['notebook', 'scrape'])
args = parser.parse_args()
if args.mode == 'notebook':
    command = [sys.executable, '-m', 'jupyterlab', '--ServerApp.ip=127.0.0.1',
               '--ServerApp.default_url=/lab/tree/RockAutoScraper.ipynb']
else:
    command = [sys.executable, str(ROOT / 'rockauto_scraper.py')]
raise SystemExit(subprocess.call(command, cwd=ROOT))
