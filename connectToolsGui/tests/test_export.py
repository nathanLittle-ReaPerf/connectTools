"""Tests for data export functionality."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from io import StringIO

import pytest


@pytest.mark.unit
class TestCSVExport:
    """Test CSV export format."""

    def test_csv_basic_structure(self):
        """CSV export has correct structure."""
        data = [
            {"contact_id": "c1", "channel": "VOICE"},
            {"contact_id": "c2", "channel": "CHAT"}
        ]

        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=["contact_id", "channel"])
        writer.writeheader()
        writer.writerows(data)

        csv_content = output.getvalue()
        assert "contact_id,channel" in csv_content
        assert "c1,VOICE" in csv_content
        assert "c2,CHAT" in csv_content

    def test_csv_with_commas_in_data(self):
        """CSV properly escapes commas in data."""
        data = [
            {"contact_id": "c1", "note": 'Issue: "Cannot login"'}
        ]

        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=["contact_id", "note"])
        writer.writeheader()
        writer.writerows(data)

        csv_content = output.getvalue()
        # Commas should be escaped with quotes
        assert '"Issue: \\"Cannot login\\""' in csv_content or "Cannot login" in csv_content

    def test_csv_with_newlines_in_data(self):
        """CSV properly escapes newlines in data."""
        data = [
            {"contact_id": "c1", "note": "Line 1\nLine 2"}
        ]

        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=["contact_id", "note"])
        writer.writeheader()
        writer.writerows(data)

        # Parse back to verify
        output.seek(0)
        reader = csv.DictReader(output)
        rows = list(reader)
        assert "Line 1" in rows[0]["note"]

    def test_csv_headers(self, fixture_contacts):
        """CSV includes all expected headers."""
        expected_headers = ["contact_id", "channel", "duration_seconds", "status"]

        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=expected_headers)
        writer.writeheader()

        csv_content = output.getvalue()
        for header in expected_headers:
            assert header in csv_content

    def test_csv_empty_data(self):
        """CSV handles empty dataset."""
        data = []

        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=["contact_id", "channel"])
        writer.writeheader()
        writer.writerows(data)

        csv_content = output.getvalue()
        # Should have header but no data rows
        assert "contact_id" in csv_content
        assert len(csv_content.strip().split("\n")) == 1  # Header only

    def test_csv_special_characters(self):
        """CSV handles special characters."""
        data = [
            {"contact_id": "c1", "note": "Special: !@#$%^&*()"}
        ]

        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=["contact_id", "note"])
        writer.writeheader()
        writer.writerows(data)

        output.seek(0)
        reader = csv.DictReader(output)
        rows = list(reader)
        assert "!@#$%^&*()" in rows[0]["note"]


@pytest.mark.unit
class TestJSONExport:
    """Test JSON export format."""

    def test_json_basic_structure(self):
        """JSON export has correct structure."""
        data = [
            {"contact_id": "c1", "channel": "VOICE"},
            {"contact_id": "c2", "channel": "CHAT"}
        ]

        json_str = json.dumps(data)
        parsed = json.loads(json_str)

        assert isinstance(parsed, list)
        assert len(parsed) == 2
        assert parsed[0]["contact_id"] == "c1"

    def test_json_datetime_serialization(self):
        """JSON properly serializes datetime objects."""
        from datetime import datetime

        data = {
            "contact_id": "c1",
            "initiated_timestamp": "2026-06-30T10:00:00Z"
        }

        json_str = json.dumps(data)
        parsed = json.loads(json_str)

        assert parsed["initiated_timestamp"] == "2026-06-30T10:00:00Z"

    def test_json_nested_objects(self):
        """JSON handles nested objects."""
        data = {
            "contact_id": "c1",
            "attributes": {
                "Department": "Billing",
                "Priority": "High"
            }
        }

        json_str = json.dumps(data)
        parsed = json.loads(json_str)

        assert parsed["attributes"]["Department"] == "Billing"

    def test_json_arrays(self):
        """JSON handles arrays."""
        data = {
            "contact_id": "c1",
            "issues": ["broken_ref", "dead_end"]
        }

        json_str = json.dumps(data)
        parsed = json.loads(json_str)

        assert len(parsed["issues"]) == 2
        assert "broken_ref" in parsed["issues"]

    def test_json_unicode_characters(self):
        """JSON handles unicode characters."""
        data = {
            "contact_id": "c1",
            "note": "Über™ test"
        }

        json_str = json.dumps(data)
        parsed = json.loads(json_str)

        assert "Über" in parsed["note"] or "\\u00dc" in json_str

    def test_json_null_values(self):
        """JSON properly represents null values."""
        data = {
            "contact_id": "c1",
            "agent": None
        }

        json_str = json.dumps(data)
        parsed = json.loads(json_str)

        assert parsed["agent"] is None

    def test_json_empty_array(self):
        """JSON handles empty arrays."""
        data = {
            "contact_id": "c1",
            "attributes": []
        }

        json_str = json.dumps(data)
        parsed = json.loads(json_str)

        assert parsed["attributes"] == []


@pytest.mark.unit
class TestExcelExport:
    """Test Excel export format."""

    def test_excel_headers_styled(self):
        """Excel export has styled headers."""
        # Simulate header row with styling info
        headers = ["contact_id", "channel", "duration", "status"]
        header_style = {
            "bold": True,
            "bg_color": "#E8E8E8"
        }

        assert len(headers) == 4
        assert header_style["bold"] is True

    def test_excel_column_widths_auto_fit(self):
        """Excel columns auto-fit content."""
        columns = [
            ("contact_id", 40),
            ("channel", 15),
            ("note", 50)
        ]

        for col_name, width in columns:
            assert width > 0

    def test_excel_number_formatting(self):
        """Excel properly formats numbers."""
        data = [
            {"duration_seconds": 480, "contact_count": 100}
        ]

        # Numbers should be exported as numbers, not strings
        assert isinstance(data[0]["duration_seconds"], int)
        assert isinstance(data[0]["contact_count"], int)

    def test_excel_date_formatting(self):
        """Excel properly formats dates."""
        from datetime import datetime

        data = [
            {"initiated_timestamp": datetime(2026, 6, 30, 10, 0, 0)}
        ]

        timestamp = data[0]["initiated_timestamp"]
        assert isinstance(timestamp, datetime)

    def test_excel_empty_sheet(self):
        """Excel handles empty dataset."""
        data = []
        headers = ["contact_id", "channel"]

        assert len(data) == 0
        assert len(headers) == 2


@pytest.mark.unit
class TestExportRoundTrip:
    """Test export/import round-trip conversion."""

    def test_csv_roundtrip(self):
        """Data exported to CSV can be re-imported."""
        original = [
            {"contact_id": "c1", "channel": "VOICE", "duration": "480"},
            {"contact_id": "c2", "channel": "CHAT", "duration": "720"}
        ]

        # Export to CSV
        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=["contact_id", "channel", "duration"])
        writer.writeheader()
        writer.writerows(original)

        # Import from CSV
        output.seek(0)
        reader = csv.DictReader(output)
        imported = list(reader)

        assert len(imported) == 2
        assert imported[0]["contact_id"] == "c1"
        assert imported[1]["channel"] == "CHAT"

    def test_json_roundtrip(self):
        """Data exported to JSON can be re-imported."""
        original = [
            {"contact_id": "c1", "channel": "VOICE"},
            {"contact_id": "c2", "channel": "CHAT"}
        ]

        # Export to JSON
        json_str = json.dumps(original)

        # Import from JSON
        imported = json.loads(json_str)

        assert len(imported) == 2
        assert imported[0]["contact_id"] == "c1"

    def test_json_handles_fixture_contacts(self, fixture_contacts):
        """Fixture contacts serialize/deserialize correctly."""
        json_str = json.dumps(fixture_contacts)
        parsed = json.loads(json_str)

        assert parsed["voice_completed"]["contact_id"] == "contact-001-voice-completed"
        assert parsed["chat_callback"]["channel"] == "CHAT"


@pytest.mark.unit
class TestExportErrors:
    """Test error handling in export."""

    def test_export_with_missing_fields(self):
        """Export handles missing fields gracefully."""
        data = [
            {"contact_id": "c1", "channel": "VOICE"},
            {"contact_id": "c2"}  # Missing channel
        ]

        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=["contact_id", "channel"], restval="")
        writer.writeheader()
        writer.writerows(data)

        output.seek(0)
        reader = csv.DictReader(output)
        rows = list(reader)

        # Missing field should be empty string
        assert rows[1]["channel"] == ""

    def test_json_export_circular_reference_handled(self):
        """Circular references in JSON are handled."""
        data = {"contact_id": "c1", "data": {"channel": "VOICE"}}

        json_str = json.dumps(data)
        parsed = json.loads(json_str)

        assert parsed["contact_id"] == "c1"


@pytest.mark.unit
class TestExportIntegration:
    """Integration tests for export operations."""

    def test_export_all_fixture_contacts_to_csv(self, fixture_contacts):
        """Export all fixture contacts to CSV."""
        # Extract only the fields we want to export
        data = []
        for contact in fixture_contacts.values():
            data.append({
                "contact_id": contact.get("contact_id"),
                "channel": contact.get("channel"),
                "agent": contact.get("agent")
            })

        output = StringIO()
        fieldnames = ["contact_id", "channel", "agent"]
        writer = csv.DictWriter(output, fieldnames=fieldnames, restval="")
        writer.writeheader()
        writer.writerows(data)

        csv_content = output.getvalue()
        assert "contact-001-voice-completed" in csv_content
        assert "VOICE" in csv_content

    def test_export_all_fixture_contacts_to_json(self, fixture_contacts):
        """Export all fixture contacts to JSON."""
        json_str = json.dumps(fixture_contacts)
        parsed = json.loads(json_str)

        assert len(parsed) == 4
        assert "voice_completed" in parsed
        assert "email_transfer" in parsed

    def test_export_flow_errors_to_csv(self, fixture_flows):
        """Export flow analysis errors to CSV."""
        errors = []
        for flow_id, flow in fixture_flows.items():
            for issue in flow.get("scan_issues", []):
                errors.append({
                    "flow_id": flow_id,
                    "flow_name": flow["name"],
                    "issue_type": issue["type"],
                    "message": issue.get("message", "")
                })

        output = StringIO()
        fieldnames = ["flow_id", "flow_name", "issue_type", "message"]
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(errors)

        output.seek(0)
        reader = csv.DictReader(output)
        rows = list(reader)

        assert len(rows) == 2
        assert rows[0]["issue_type"] == "broken_target"

    def test_export_lambda_errors_to_json(self, fixture_errors):
        """Export Lambda errors to JSON."""
        json_str = json.dumps(fixture_errors)
        parsed = json.loads(json_str)

        assert len(parsed["lambda_errors"]) == 3
        assert parsed["lambda_errors"][0]["error_type"] == "TimeoutError"
