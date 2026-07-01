"""pytest configuration and shared fixtures."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest


# Add parent directories to path so we can import app modules
TESTS_DIR = Path(__file__).parent
PROJECT_DIR = TESTS_DIR.parent
sys.path.insert(0, str(PROJECT_DIR))
sys.path.insert(0, str(PROJECT_DIR.parent / "lib"))
sys.path.insert(0, str(PROJECT_DIR.parent / "toolbox"))


# ══════════════════════════════════════════════════════════════════════════════
# Fixtures: Test Data
# ══════════════════════════════════════════════════════════════════════════════


@pytest.fixture
def fixture_profiles() -> dict:
    """Load test profiles from fixtures/profiles.json."""
    path = TESTS_DIR / "fixtures" / "profiles.json"
    return json.loads(path.read_text())


@pytest.fixture
def fixture_contacts() -> dict:
    """Load test contacts from fixtures/contacts.json."""
    path = TESTS_DIR / "fixtures" / "contacts.json"
    return json.loads(path.read_text())


@pytest.fixture
def fixture_flows() -> dict:
    """Load test flows from fixtures/flows.json."""
    path = TESTS_DIR / "fixtures" / "flows.json"
    return json.loads(path.read_text())


@pytest.fixture
def fixture_errors() -> dict:
    """Load test Lambda errors from fixtures/errors.json."""
    path = TESTS_DIR / "fixtures" / "errors.json"
    return json.loads(path.read_text())


# ══════════════════════════════════════════════════════════════════════════════
# Fixtures: Temporary Directories
# ══════════════════════════════════════════════════════════════════════════════


@pytest.fixture
def temp_config_file(tmp_path) -> Path:
    """Temporary config file for test profiles."""
    return tmp_path / "ct_config.json"


@pytest.fixture
def temp_aws_credentials(tmp_path) -> Path:
    """Temporary AWS credentials file."""
    return tmp_path / "credentials"


# ══════════════════════════════════════════════════════════════════════════════
# Fixtures: Mock Clients
# ══════════════════════════════════════════════════════════════════════════════


@pytest.fixture
def mock_boto_client() -> MagicMock:
    """Mock boto3 Connect client."""
    return MagicMock()


@pytest.fixture
def mock_streamlit() -> MagicMock:
    """Mock streamlit module."""
    return MagicMock()


# ══════════════════════════════════════════════════════════════════════════════
# Fixtures: Sample Data
# ══════════════════════════════════════════════════════════════════════════════


@pytest.fixture
def sample_contact_id() -> str:
    """Valid sample contact ID."""
    return "contact-001-voice-completed"


@pytest.fixture
def sample_instance_id() -> str:
    """Valid sample instance ID."""
    return "12345678-1234-1234-1234-123456789012"


@pytest.fixture
def sample_flow_id() -> str:
    """Valid sample flow ID."""
    return "flow-001-good"


@pytest.fixture
def sample_queue_id() -> str:
    """Valid sample queue ID."""
    return "queue-001"


@pytest.fixture
def sample_date_range() -> dict:
    """Valid sample date range."""
    return {
        "start": "2026-06-30",
        "end": "2026-06-30"
    }


# ══════════════════════════════════════════════════════════════════════════════
# Fixtures: Test Configuration
# ══════════════════════════════════════════════════════════════════════════════


@pytest.fixture
def test_profile_prod() -> dict:
    """Production test profile configuration."""
    return {
        "display_name": "Production Test",
        "instance_id": "12345678-1234-1234-1234-123456789012",
        "region": "us-east-1",
        "log_group": "/aws/connect/prod-instance"
    }


@pytest.fixture
def test_profile_dev() -> dict:
    """Development test profile configuration."""
    return {
        "display_name": "Development Test",
        "instance_id": "87654321-4321-4321-4321-210987654321",
        "region": "us-west-2",
        "log_group": "/aws/connect/dev-instance"
    }


# ══════════════════════════════════════════════════════════════════════════════
# Pytest Hooks
# ══════════════════════════════════════════════════════════════════════════════


def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line(
        "markers", "unit: Unit tests (no AWS calls)"
    )
    config.addinivalue_line(
        "markers", "integration: Integration tests (mocked AWS)"
    )
    config.addinivalue_line(
        "markers", "manual: Manual tests (real AWS needed)"
    )
    config.addinivalue_line(
        "markers", "slow: Tests that take >1 second"
    )


# ══════════════════════════════════════════════════════════════════════════════
# Test Session Markers
# ══════════════════════════════════════════════════════════════════════════════


def pytest_collection_modifyitems(config, items):
    """Auto-mark tests based on filename patterns."""
    for item in items:
        if "test_api_mocks" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "test_ui_mock" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        else:
            item.add_marker(pytest.mark.unit)
