import sys
from pathlib import Path

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

PROJECT_ROOT = BACKEND_ROOT.parent
SAMPLES = PROJECT_ROOT / "samples"


@pytest.fixture(scope="session", autouse=True)
def ensure_samples():
    from scripts.create_samples import main

    if not (SAMPLES / "20210001_张三.docx").exists():
        main()
