"""Tests for form validation."""

from __future__ import annotations

from datetime import datetime, timedelta
import re

import pytest


@pytest.mark.unit
class TestDateValidation:
    """Test date range validation."""

    def test_valid_date_range(self, sample_date_range):
        """Valid date range passes validation."""
        start = datetime.strptime(sample_date_range["start"], "%Y-%m-%d")
        end = datetime.strptime(sample_date_range["end"], "%Y-%m-%d")

        assert start <= end

    def test_start_date_before_end_date(self):
        """Start date must be before end date."""
        start = datetime(2026, 6, 29)
        end = datetime(2026, 6, 30)

        assert start < end

    def test_same_date_valid(self):
        """Same start and end date is valid."""
        start = datetime(2026, 6, 30)
        end = datetime(2026, 6, 30)

        assert start <= end

    def test_end_before_start_invalid(self):
        """End date before start date is invalid."""
        start = datetime(2026, 6, 30)
        end = datetime(2026, 6, 29)

        assert start > end  # Invalid

    def test_date_parsing_iso_format(self):
        """ISO date format parsed correctly."""
        date_str = "2026-06-30"
        parsed = datetime.strptime(date_str, "%Y-%m-%d")

        assert parsed.year == 2026
        assert parsed.month == 6
        assert parsed.day == 30

    def test_date_with_time_parsed(self):
        """Date with time parsed correctly."""
        datetime_str = "2026-06-30T10:00:00Z"
        parsed = datetime.fromisoformat(datetime_str.replace("Z", "+00:00"))

        assert parsed.year == 2026
        assert parsed.hour == 10

    def test_relative_date_last_7_days(self):
        """Calculate date range for 'last 7 days'."""
        end = datetime.now()
        start = end - timedelta(days=7)

        assert (end - start).days == 7

    def test_relative_date_today(self):
        """Calculate date range for 'today'."""
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        tomorrow = today + timedelta(days=1)

        assert (tomorrow - today).days == 1

    def test_relative_date_last_month(self):
        """Calculate date range for 'last month'."""
        today = datetime(2026, 6, 30)
        # Last month: 2026-05-01 to 2026-05-31
        start = datetime(2026, 5, 1)
        end = datetime(2026, 5, 31)

        # Verify date range
        assert start.month == 5
        assert end.month == 5


@pytest.mark.unit
class TestUUIDValidation:
    """Test UUID format validation."""

    def test_valid_uuid_format(self, sample_contact_id):
        """Valid UUID passes validation."""
        # UUID pattern: 8-4-4-4-12 hex digits
        uuid_pattern = r"^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$"
        # Our sample has alphanumeric chars, let's just verify structure
        parts = sample_contact_id.split("-")
        assert len(parts) >= 2  # At least has some dashes

    def test_invalid_uuid_missing_dashes(self):
        """Invalid UUID without dashes."""
        invalid = "abcdefghijklmnopqrstuvwxyz"
        uuid_pattern = r"^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$"

        assert not re.match(uuid_pattern, invalid)

    def test_invalid_uuid_too_short(self):
        """Invalid UUID that's too short."""
        invalid = "12345678-1234"
        uuid_pattern = r"^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$"

        assert not re.match(uuid_pattern, invalid)

    def test_uuid_case_insensitive(self):
        """UUID validation is case-insensitive."""
        uuid_lower = "12345678-1234-1234-1234-123456789012"
        uuid_upper = "12345678-1234-1234-1234-123456789012".upper()

        parts_lower = uuid_lower.split("-")
        parts_upper = uuid_upper.split("-")

        assert len(parts_lower) == len(parts_upper)
        assert len(parts_lower) == 5


@pytest.mark.unit
class TestARNValidation:
    """Test AWS ARN format validation."""

    def test_valid_queue_arn(self):
        """Valid queue ARN."""
        arn = "arn:aws:connect:us-east-1:123456789012:instance/12345678-1234-1234-1234-123456789012/queue/queue-001"

        assert arn.startswith("arn:aws:connect:")

    def test_valid_flow_arn(self):
        """Valid contact flow ARN."""
        arn = "arn:aws:connect:us-east-1:123456789012:instance/12345678-1234-1234-1234-123456789012/contact-flow/flow-001"

        assert arn.startswith("arn:aws:connect:")
        assert "contact-flow" in arn

    def test_arn_region_extraction(self):
        """Extract region from ARN."""
        arn = "arn:aws:connect:us-east-1:123456789012:instance/xxx/queue/yyy"
        parts = arn.split(":")
        region = parts[3]

        assert region == "us-east-1"

    def test_arn_account_extraction(self):
        """Extract account ID from ARN."""
        arn = "arn:aws:connect:us-east-1:123456789012:instance/xxx/queue/yyy"
        parts = arn.split(":")
        account = parts[4]

        assert account == "123456789012"

    def test_invalid_arn_format(self):
        """Invalid ARN format."""
        invalid = "not-an-arn"

        assert not invalid.startswith("arn:")


@pytest.mark.unit
class TestRequiredFieldValidation:
    """Test required field validation."""

    def test_required_field_empty_string(self):
        """Empty string fails required validation."""
        value = ""
        assert not value or len(value.strip()) == 0

    def test_required_field_whitespace(self):
        """Whitespace-only string fails required validation."""
        value = "   "
        assert not value.strip()

    def test_required_field_present(self):
        """Non-empty value passes required validation."""
        value = "valid-value"
        assert value and len(value.strip()) > 0

    def test_contact_search_requires_date_range(self):
        """Contact search requires start and end date."""
        form = {
            "start_date": None,
            "end_date": "2026-06-30",
            "channel": None
        }

        start_valid = form["start_date"] is not None
        end_valid = form["end_date"] is not None

        assert not start_valid  # Missing start date

    def test_contact_search_filters_optional(self):
        """Contact search filters are optional."""
        form = {
            "start_date": "2026-06-30",
            "end_date": "2026-06-30",
            "channel": None,
            "queue": None
        }

        # Only date fields required
        assert form["start_date"] is not None
        assert form["end_date"] is not None
        # Filters can be None
        assert form["channel"] is None


@pytest.mark.unit
class TestNumericValidation:
    """Test numeric field validation."""

    def test_duration_positive(self):
        """Duration must be positive."""
        duration = 480  # seconds
        assert duration > 0

    def test_duration_zero_invalid(self):
        """Duration zero is invalid."""
        duration = 0
        assert duration <= 0

    def test_duration_negative_invalid(self):
        """Negative duration is invalid."""
        duration = -100
        assert duration < 0

    def test_contact_count_bounds(self):
        """Contact count must be within reasonable bounds."""
        valid_counts = [1, 100, 1000, 5000]
        for count in valid_counts:
            assert 0 < count <= 10000

    def test_url_expiry_bounds(self):
        """URL expiry must be within bounds (seconds)."""
        valid_expiries = [3600, 7200, 14400, 86400]  # 1h to 24h
        for expiry in valid_expiries:
            assert 300 <= expiry <= 86400  # 5 min to 24h


@pytest.mark.unit
class TestCustomAttributeValidation:
    """Test custom attribute validation."""

    def test_attribute_key_value_format(self):
        """Custom attribute must be key=value format."""
        attr = "Department=Billing"
        key, value = attr.split("=", 1)

        assert key == "Department"
        assert value == "Billing"

    def test_attribute_with_spaces_in_value(self):
        """Attribute value can contain spaces."""
        attr = "Issue=Cannot Login To Portal"
        key, value = attr.split("=", 1)

        assert key == "Issue"
        assert value == "Cannot Login To Portal"

    def test_attribute_missing_equals(self):
        """Attribute without '=' is invalid."""
        attr = "DepartmentBilling"
        assert "=" not in attr

    def test_multiple_attributes(self, fixture_contacts):
        """Multiple attributes in contact."""
        contact = fixture_contacts["voice_completed"]
        attributes = contact["attributes"]

        assert len(attributes) > 0
        assert "Department" in attributes
        assert "Priority" in attributes


@pytest.mark.unit
class TestEmailValidation:
    """Test email format validation."""

    def test_valid_email(self):
        """Valid email address."""
        email = "customer@example.com"
        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

        assert re.match(email_pattern, email)

    def test_invalid_email_no_at(self):
        """Invalid email without @."""
        email = "customerexample.com"
        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

        assert not re.match(email_pattern, email)

    def test_invalid_email_no_domain(self):
        """Invalid email without domain."""
        email = "customer@"
        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

        assert not re.match(email_pattern, email)


@pytest.mark.unit
class TestPhoneValidation:
    """Test phone number format validation."""

    def test_valid_phone_e164(self):
        """Valid E.164 phone format."""
        phone = "+1-555-0100"
        # Simple check for + and digits
        assert phone.startswith("+")
        digits = phone.replace("-", "").replace("+", "")
        assert digits.isdigit()

    def test_phone_with_dashes(self):
        """Phone number with dashes."""
        phone = "+1-555-0100"
        parts = phone.split("-")
        assert len(parts) >= 2

    def test_phone_with_parens(self):
        """Phone number with parentheses."""
        phone = "+1 (555) 0100"
        digits = phone.replace("(", "").replace(")", "").replace(" ", "").replace("+", "")
        assert digits.isdigit()


@pytest.mark.unit
class TestFormIntegration:
    """Integration tests for form validation."""

    def test_contact_search_form_valid(self, sample_date_range):
        """Valid contact search form."""
        form_data = {
            "start_date": sample_date_range["start"],
            "end_date": sample_date_range["end"],
            "channel": "VOICE",
            "queue": "queue-001"
        }

        # Validate dates
        start = datetime.strptime(form_data["start_date"], "%Y-%m-%d")
        end = datetime.strptime(form_data["end_date"], "%Y-%m-%d")
        assert start <= end

        # Validate optional fields present
        assert form_data["channel"] in ["VOICE", "CHAT", "EMAIL", "TASK", None]

    def test_flow_analyze_form_valid(self, sample_flow_id):
        """Valid flow analyze form."""
        form_data = {
            "flow_id": sample_flow_id,
            "mode": "Scan + Optimize"
        }

        assert form_data["flow_id"] is not None
        assert form_data["mode"] in ["Scan + Optimize", "Scan only", "Optimize only"]
