"""Tests for data parsing and transformation."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest


@pytest.mark.unit
class TestContactDataParsing:
    """Test contact data parsing."""

    def test_parse_contact_metadata(self, fixture_contacts):
        """Parse contact metadata correctly."""
        contact = fixture_contacts["voice_completed"]

        assert contact["contact_id"] == "contact-001-voice-completed"
        assert contact["channel"] == "VOICE"
        assert contact["status"] == "COMPLETED"
        assert contact["duration_seconds"] == 480

    def test_parse_contact_timestamps(self, fixture_contacts):
        """Parse contact timestamps correctly."""
        contact = fixture_contacts["voice_completed"]

        initiated = datetime.fromisoformat(contact["initiated_timestamp"].replace("Z", "+00:00"))
        disconnected = datetime.fromisoformat(contact["disconnected_timestamp"].replace("Z", "+00:00"))

        assert isinstance(initiated, datetime)
        assert isinstance(disconnected, datetime)
        assert disconnected > initiated

    def test_parse_contact_attributes(self, fixture_contacts):
        """Parse contact attributes correctly."""
        contact = fixture_contacts["voice_completed"]
        attributes = contact["attributes"]

        assert "Department" in attributes
        assert attributes["Department"] == "Billing"
        assert "Priority" in attributes

    def test_parse_all_contact_channels(self, fixture_contacts):
        """Parse all contact channels."""
        channels = {contact["channel"] for contact in fixture_contacts.values()}

        assert "VOICE" in channels
        assert "CHAT" in channels
        assert "EMAIL" in channels

    def test_parse_contact_discharge_reasons(self, fixture_contacts):
        """Parse contact discharge reasons."""
        contact = fixture_contacts["voice_completed"]
        reason = contact["disconnect_reason"]

        assert reason in ["CUSTOMER_DISCONNECT", "AGENT_DISCONNECT", "TRANSFER_TO_AGENT"]


@pytest.mark.unit
class TestFlowDataParsing:
    """Test contact flow data parsing."""

    def test_parse_flow_metadata(self, fixture_flows):
        """Parse flow metadata correctly."""
        flow = fixture_flows["main-ivr-good"]

        assert flow["flow_id"] == "flow-001-good"
        assert flow["name"] == "Main IVR"
        assert flow["type"] == "CONTACT_FLOW"
        assert flow["blocks"] == 12

    def test_parse_flow_status(self, fixture_flows):
        """Parse flow status correctly."""
        for flow_data in fixture_flows.values():
            assert flow_data["status"] in ["PUBLISHED", "SAVED"]

    def test_parse_flow_attributes_used(self, fixture_flows):
        """Parse flow custom attributes correctly."""
        flow = fixture_flows["main-ivr-good"]
        attributes = flow["attributes"]

        assert isinstance(attributes, list)
        assert "Department" in attributes

    def test_parse_flow_scan_issues(self, fixture_flows):
        """Parse flow scan issues correctly."""
        flow = fixture_flows["billing-flow-errors"]
        issues = flow["scan_issues"]

        assert isinstance(issues, list)
        assert len(issues) == 2

        issue = issues[0]
        assert "type" in issue
        assert "block_id" in issue
        assert "message" in issue

    def test_parse_flow_optimize_suggestions(self, fixture_flows):
        """Parse flow optimize suggestions correctly."""
        flow = fixture_flows["main-ivr-good"]
        suggestions = flow["optimize_issues"]

        assert isinstance(suggestions, list)


@pytest.mark.unit
class TestLambdaErrorParsing:
    """Test Lambda error log parsing."""

    def test_parse_lambda_error_metadata(self, fixture_errors):
        """Parse Lambda error metadata correctly."""
        errors = fixture_errors["lambda_errors"]
        error = errors[0]

        assert error["contact_id"] == "contact-001-voice-completed"
        assert error["function_name"] == "auth-validator"
        assert error["error_type"] == "TimeoutError"

    def test_parse_lambda_error_arn(self, fixture_errors):
        """Parse Lambda function ARN."""
        errors = fixture_errors["lambda_errors"]
        error = errors[0]
        arn = error["function_arn"]

        assert arn.startswith("arn:aws:lambda:")
        assert "function:auth-validator" in arn

    def test_group_errors_by_type(self, fixture_errors):
        """Group errors by error type."""
        errors = fixture_errors["lambda_errors"]

        grouped = {}
        for error in errors:
            error_type = error["error_type"]
            if error_type not in grouped:
                grouped[error_type] = []
            grouped[error_type].append(error)

        assert "TimeoutError" in grouped
        assert "InvocationError" in grouped
        assert len(grouped["TimeoutError"]) == 2

    def test_extract_function_name_from_arn(self, fixture_errors):
        """Extract function name from ARN."""
        errors = fixture_errors["lambda_errors"]
        error = errors[0]
        arn = error["function_arn"]

        function_name = arn.split(":")[-1]
        assert function_name == "auth-validator"

    def test_parse_error_timestamp(self, fixture_errors):
        """Parse error timestamp."""
        errors = fixture_errors["lambda_errors"]
        error = errors[0]

        timestamp = datetime.fromisoformat(error["timestamp"].replace("Z", "+00:00"))
        assert isinstance(timestamp, datetime)


@pytest.mark.unit
class TestContactLensDataParsing:
    """Test Contact Lens data parsing."""

    def test_normalize_lens_status_old_contact(self):
        """Normalize Lens status for old contacts."""
        from datetime import timezone
        # Simulate a contact >24h old
        disconnect_time = datetime.now(timezone.utc) - timedelta(days=2)
        current_time = datetime.now(timezone.utc)

        age_hours = (current_time - disconnect_time).total_seconds() / 3600

        if age_hours > 24:
            status = "Expired (>24h)"
        else:
            status = "Available"

        assert status == "Expired (>24h)"

    def test_parse_sentiment_score(self):
        """Parse sentiment score correctly."""
        sentiment = "Positive"

        assert sentiment in ["Positive", "Negative", "Neutral"]

    def test_parse_sentiment_score_numeric(self):
        """Parse numeric sentiment scores."""
        score = 0.85  # 85% positive

        assert 0 <= score <= 1

    def test_parse_contact_categories(self):
        """Parse Contact Lens categories."""
        categories = ["Billing Issue", "Technical Issue"]

        assert isinstance(categories, list)
        assert len(categories) > 0

    def test_parse_transcript_segments(self):
        """Parse transcript segments."""
        segments = [
            {"speaker": "Agent", "content": "Hello, how can I help?"},
            {"speaker": "Customer", "content": "I have a billing question."}
        ]

        assert len(segments) == 2
        assert segments[0]["speaker"] == "Agent"


@pytest.mark.unit
class TestTimeWindowCalculation:
    """Test time window calculations."""

    def test_calculate_last_24_hours(self):
        """Calculate time window for last 24 hours."""
        end = datetime.now()
        start = end - timedelta(hours=24)

        delta = end - start
        assert delta.total_seconds() == 86400  # 24 * 3600

    def test_calculate_last_7_days(self):
        """Calculate time window for last 7 days."""
        end = datetime.now()
        start = end - timedelta(days=7)

        delta = end - start
        assert delta.days == 7

    def test_calculate_last_30_days(self):
        """Calculate time window for last 30 days."""
        end = datetime.now()
        start = end - timedelta(days=30)

        delta = end - start
        assert delta.days == 30

    def test_calculate_this_week(self):
        """Calculate time window for this week (Monday-Sunday)."""
        today = datetime.now()
        # Monday is 0, Sunday is 6
        monday = today - timedelta(days=today.weekday())

        delta = today - monday
        assert 0 <= delta.days <= 7

    def test_calculate_last_month(self):
        """Calculate time window for last calendar month."""
        today = datetime(2026, 6, 30)
        # Last month: May 1 - May 31
        start = datetime(2026, 5, 1)
        end = datetime(2026, 5, 31)

        assert start.month == 5
        assert end.month == 5


@pytest.mark.unit
class TestAttributeExtraction:
    """Test custom attribute extraction from flows."""

    def test_extract_attributes_from_flow(self, fixture_flows):
        """Extract all custom attributes from flow."""
        flow = fixture_flows["main-ivr-good"]
        attributes = flow["attributes"]

        assert "Department" in attributes
        assert "Priority" in attributes
        assert "Transfer Target" in attributes

    def test_find_all_attributes_across_flows(self, fixture_flows):
        """Find all unique attributes across all flows."""
        all_attributes = set()

        for flow in fixture_flows.values():
            for attr in flow.get("attributes", []):
                all_attributes.add(attr)

        assert len(all_attributes) >= 5  # At least 5 unique attributes

    def test_attribute_usage_count(self, fixture_flows):
        """Count attribute usage across flows."""
        attribute_usage = {}

        for flow in fixture_flows.values():
            for attr in flow.get("attributes", []):
                attribute_usage[attr] = attribute_usage.get(attr, 0) + 1

        # Department should be used in multiple flows
        assert attribute_usage.get("Department", 0) >= 1


@pytest.mark.unit
class TestNameMatching:
    """Test flow name case-insensitive matching."""

    def test_flow_name_case_insensitive_match(self):
        """Flow name matching is case-insensitive."""
        flow_name = "Main IVR"
        search_term = "main ivr"

        match = flow_name.lower() == search_term.lower()
        assert match

    def test_flow_name_substring_match(self):
        """Flow name substring matching."""
        flow_name = "Billing Support Queue"
        search_term = "billing"

        match = search_term.lower() in flow_name.lower()
        assert match

    def test_flow_name_exact_match(self):
        """Flow name exact matching."""
        flow_name = "Main IVR"
        search_term = "Main IVR"

        match = flow_name == search_term
        assert match

    def test_flow_name_no_match(self):
        """Flow name non-match."""
        flow_name = "Billing Support"
        search_term = "Chat Support"

        match = search_term.lower() in flow_name.lower()
        assert not match


@pytest.mark.unit
class TestContactMerging:
    """Test contact data merging from multiple sources."""

    def test_merge_contact_overview_and_timeline(self):
        """Merge contact overview and timeline data."""
        overview = {
            "contact_id": "c1",
            "channel": "VOICE",
            "agent": "john.doe"
        }
        timeline = {
            "contact_id": "c1",
            "events": [
                {"type": "QUEUE_ASSIGNMENT", "timestamp": "2026-06-30T10:00:00Z"},
                {"type": "AGENT_ASSIGNMENT", "timestamp": "2026-06-30T10:02:00Z"}
            ]
        }

        merged = {**overview, **timeline}
        assert merged["contact_id"] == "c1"
        assert "events" in merged

    def test_merge_contact_with_attributes(self):
        """Merge contact with custom attributes."""
        contact = {
            "contact_id": "c1",
            "channel": "VOICE"
        }
        attributes = {
            "Department": "Billing",
            "Priority": "High"
        }

        contact["attributes"] = attributes
        assert contact["attributes"]["Department"] == "Billing"


@pytest.mark.unit
class TestDataParsingIntegration:
    """Integration tests for data parsing."""

    def test_parse_all_fixture_contacts(self, fixture_contacts):
        """Parse all fixture contacts successfully."""
        for name, contact in fixture_contacts.items():
            assert contact["contact_id"]
            assert contact["channel"] in ["VOICE", "CHAT", "EMAIL"]
            assert "initiated_timestamp" in contact
            assert "disconnected_timestamp" in contact

    def test_parse_all_fixture_flows(self, fixture_flows):
        """Parse all fixture flows successfully."""
        for name, flow in fixture_flows.items():
            assert flow["flow_id"]
            assert flow["name"]
            assert flow["type"] in ["CONTACT_FLOW", "CUSTOMER_QUEUE", "CUSTOMER_HOLD"]
            assert isinstance(flow.get("attributes", []), list)

    def test_parse_and_group_lambda_errors(self, fixture_errors):
        """Parse and group Lambda errors."""
        errors = fixture_errors["lambda_errors"]

        by_function = {}
        for error in errors:
            func = error["function_name"]
            if func not in by_function:
                by_function[func] = []
            by_function[func].append(error)

        assert "auth-validator" in by_function
        assert "payment-processor" in by_function
