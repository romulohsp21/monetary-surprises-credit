import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import data  # noqa: E402
from src.panel import build_panel  # noqa: E402


@pytest.fixture(scope="session")
def meetings():
    return data.fetch_copom_meetings()


@pytest.fixture(scope="session")
def focus():
    return data.fetch_focus_selic()


@pytest.fixture(scope="session")
def sgs():
    return data.fetch_all_sgs()


@pytest.fixture(scope="session")
def panel_and_table():
    return build_panel()
