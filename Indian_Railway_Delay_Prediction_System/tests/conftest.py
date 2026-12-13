import sys
from pathlib import Path

# Add project root to sys.path so 'src' and 'config' can be imported anywhere
PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
