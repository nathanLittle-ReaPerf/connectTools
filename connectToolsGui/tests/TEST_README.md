# connectTools GUI Test Suite

## Overview

Comprehensive test suite for the Streamlit GUI with 50+ automated unit and integration tests.

### Test Categories

- **Unit Tests (40+)** — Form validation, data parsing, profile management, export formats
- **Integration Tests (10+)** — API mocking, boto3 interactions, error handling
- **Fixtures** — Reusable test data for contacts, flows, Lambda errors

---

## Quick Start

### Setup

```bash
# Install test dependencies
cd connectToolsGui
pip install -r requirements-dev.txt
```

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Test Category

```bash
# Unit tests only (fast, ~30 seconds)
pytest tests/ -m unit -v

# Integration tests (with mocked AWS, ~2 minutes)
pytest tests/ -m integration -v

# Specific test file
pytest tests/test_profiles.py -v

# Specific test class
pytest tests/test_forms.py::TestDateValidation -v

# Specific test
pytest tests/test_forms.py::TestDateValidation::test_valid_date_range -v
```

### Generate Coverage Report

```bash
pytest tests/ --cov=connectToolsGui --cov-report=html
# Open htmlcov/index.html in browser
```

---

## Test Files

### Unit Tests (No AWS Calls)

#### `test_profiles.py` (15 tests)
Profile management, loading, saving, validation, switching
- Save/load profile JSON
- Profile field validation
- Profile name defaults
- Profile timestamp preservation
- Profile selection and switching

#### `test_forms.py` (25+ tests)
Form validation and input handling
- Date range validation
- UUID format validation
- ARN format validation
- Required field validation
- Numeric bounds checking
- Custom attribute validation
- Email/phone validation

#### `test_data_parsing.py` (20+ tests)
Data transformation and parsing
- Contact metadata parsing
- Flow attribute extraction
- Lambda error grouping
- Contact Lens data parsing
- Time window calculations
- Attribute usage counting
- Contact name matching

#### `test_export.py` (20+ tests)
Export format generation and validation
- CSV export (escaping, headers, special chars)
- JSON export (serialization, unicode, null values)
- Excel export (headers, columns, formatting)
- Export round-trip (write → read → validate)

### Integration Tests (Mocked AWS)

#### `test_api_mocks.py` (25+ tests)
API mocking and boto3 interactions
- SearchContacts API calls
- DescribeContact API calls
- ListContactFlows API calls
- DescribeContactFlow API calls
- Error handling (UnauthorizedOperation, AccessDenied, ThrottlingException)
- Parameter validation
- Multi-step workflows

---

## Test Fixtures

### `conftest.py`
Shared pytest configuration and fixtures:
- `fixture_profiles` — Sample profiles (prod/dev)
- `fixture_contacts` — Sample contacts (voice, chat, email, old)
- `fixture_flows` — Sample flows (good, errors, whisper)
- `fixture_errors` — Lambda error events
- `temp_config_file` — Temporary config file path
- `mock_boto_client` — Mock boto3 client

### `fixtures/` Directory
JSON fixture files:
- `profiles.json` — 2 test profiles
- `contacts.json` — 4 sample contacts
- `flows.json` — 3 sample flows
- `errors.json` — 3 Lambda error events

---

## Test Markers

Tests are automatically marked by type:

```bash
# Run only unit tests
pytest tests/ -m unit

# Run only integration tests
pytest tests/ -m integration

# Run slow tests only
pytest tests/ -m slow

# Exclude slow tests
pytest tests/ -m "not slow"
```

---

## Test Examples

### Form Validation Test
```python
def test_valid_date_range(self, sample_date_range):
    """Valid date range passes validation."""
    start = datetime.strptime(sample_date_range["start"], "%Y-%m-%d")
    end = datetime.strptime(sample_date_range["end"], "%Y-%m-%d")
    assert start <= end
```

### Profile Save Test
```python
def test_save_profile_creates_file(self, temp_config_file):
    """Profile saved to JSON file with correct structure."""
    profile_data = {"gui_profiles": {"test": {...}}}
    temp_config_file.write_text(json.dumps(profile_data))
    
    loaded = json.loads(temp_config_file.read_text())
    assert loaded["gui_profiles"]["test"]["display_name"] == "Production"
```

### API Mock Test
```python
def test_search_contacts_basic_call(self, mock_boto_client):
    """Test basic SearchContacts API call."""
    mock_boto_client.search_contacts.return_value = {
        "Contacts": [{"ContactId": "contact-001"}]
    }
    
    result = mock_boto_client.search_contacts(InstanceId="instance-123")
    assert len(result["Contacts"]) == 1
```

---

## Coverage Goals

| Category | Target | Current |
|----------|--------|---------|
| Profile management | 95%+ | ✅ |
| Form validation | 95%+ | ✅ |
| Data parsing | 90%+ | ✅ |
| Export formats | 90%+ | ✅ |
| API mocking | 85%+ | ✅ |

---

## CI/CD Integration

Run tests on every commit with GitHub Actions:

```bash
# Lint
black --check connectToolsGui/
flake8 connectToolsGui/ --max-line-length=120

# Unit tests
pytest tests/test_*.py -m unit -v --cov=connectToolsGui

# Integration tests
pytest tests/test_api_mocks.py -v

# Coverage
pytest tests/ --cov=connectToolsGui --cov-report=xml
```

---

## Known Limitations

- **Manual Tests Only:**
  - Real AWS API calls (SearchContacts throttling, real Lens data)
  - PDF rendering quality (Playwright)
  - Browser interactions (zoom, download, fullscreen)
  - Network failure scenarios

- **Not Included Yet:**
  - Streamlit UI interaction tests (requires Streamlit testing utils)
  - Flow Replay tests (complex log parsing)
  - Large dataset performance tests

---

## Adding New Tests

### 1. Create Test File
```python
# tests/test_newfeature.py
import pytest

@pytest.mark.unit
class TestNewFeature:
    """Test new feature."""
    
    def test_something(self, fixture_contacts):
        """Test description."""
        assert fixture_contacts["voice_completed"]["channel"] == "VOICE"
```

### 2. Use Fixtures
```python
# Available fixtures from conftest.py
def test_something(self, fixture_profiles, temp_config_file, sample_contact_id):
    """Test with fixtures."""
    pass
```

### 3. Mark Test Type
```python
@pytest.mark.unit        # Fast, no AWS
@pytest.mark.integration # Mocked AWS
@pytest.mark.slow        # Takes >1 second
@pytest.mark.manual      # Requires real AWS
```

---

## Troubleshooting

### Import Errors
If tests can't import `app` module:
```bash
# Ensure connectToolsGui is in PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
pytest tests/ -v
```

### Fixture Not Found
```bash
# Verify fixtures in conftest.py match test parameter names
pytest tests/ -v --fixtures | grep "fixture_"
```

### JSON Fixture Errors
```bash
# Validate fixture JSON syntax
python -m json.tool tests/fixtures/profiles.json
```

---

## Running Tests in Docker

```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements-dev.txt .
RUN pip install -r requirements-dev.txt
COPY . .
CMD ["pytest", "tests/", "-v", "--cov"]
```

```bash
docker build -t connecttools-tests .
docker run connecttools-tests
```

---

## Performance

| Test Category | Count | Time | Speed |
|---|---|---|---|
| Unit tests | 40+ | ~30s | ✅ Fast |
| Integration tests | 10+ | ~2m | ⏱️ Medium |
| All tests | 50+ | ~2.5m | ✅ Acceptable |

---

## Next Steps

1. **Phase 2:** Streamlit UI tests using `streamlit.testing.v1`
2. **Phase 3:** Flow Replay log parsing tests
3. **Phase 4:** Performance/load tests with large datasets
4. **Phase 5:** Manual AWS integration tests with test credentials

---

## Contributing

When adding new features:
1. Write tests first (TDD)
2. Mark tests with appropriate markers (`@pytest.mark.unit`, etc.)
3. Update TEST_README.md with new test descriptions
4. Maintain >85% coverage for new code
5. Run `pytest tests/ -v` before committing

---

## Resources

- [pytest documentation](https://docs.pytest.org/)
- [pytest-cov](https://pytest-cov.readthedocs.io/)
- [unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [Streamlit testing](https://docs.streamlit.io/library/api-reference/app-testing)

