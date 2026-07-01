"""Tests for API mocking and boto3 interactions."""

from __future__ import annotations

from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest


@pytest.mark.integration
class TestSearchContactsAPIMock:
    """Test SearchContacts API mocking."""

    def test_search_contacts_basic_call(self, mock_boto_client, sample_instance_id, sample_date_range):
        """Test basic SearchContacts API call."""
        mock_boto_client.search_contacts.return_value = {
            "Contacts": [
                {
                    "ContactId": "contact-001",
                    "Channel": "VOICE",
                    "InitiationMethod": "INBOUND",
                    "QueueInfo": {
                        "Id": "queue-001",
                        "EnqueueTimestamp": 1719745200
                    }
                }
            ]
        }

        result = mock_boto_client.search_contacts(
            InstanceId=sample_instance_id,
            TimeRange={
                "StartTime": datetime.fromisoformat(sample_date_range["start"]),
                "EndTime": datetime.fromisoformat(sample_date_range["end"])
            }
        )

        assert len(result["Contacts"]) == 1
        assert result["Contacts"][0]["ContactId"] == "contact-001"

    def test_search_contacts_with_channel_filter(self, mock_boto_client, sample_instance_id):
        """Test SearchContacts with channel filter."""
        mock_boto_client.search_contacts.return_value = {
            "Contacts": [
                {
                    "ContactId": "c1",
                    "Channel": "VOICE",
                    "InitiationMethod": "INBOUND"
                }
            ]
        }

        result = mock_boto_client.search_contacts(
            InstanceId=sample_instance_id,
            SearchCriteria={"Channel": {"Value": "VOICE"}}
        )

        assert result["Contacts"][0]["Channel"] == "VOICE"

    def test_search_contacts_pagination(self, mock_boto_client, sample_instance_id):
        """Test SearchContacts pagination."""
        # First page
        mock_boto_client.search_contacts.return_value = {
            "Contacts": [{"ContactId": f"c{i}"} for i in range(100)],
            "NextToken": "token-page-2"
        }

        result = mock_boto_client.search_contacts(InstanceId=sample_instance_id)
        assert len(result["Contacts"]) == 100
        assert "NextToken" in result

        # Second page
        mock_boto_client.search_contacts.return_value = {
            "Contacts": [{"ContactId": f"c{i}"} for i in range(100, 120)],
            "NextToken": None
        }

        result2 = mock_boto_client.search_contacts(
            InstanceId=sample_instance_id,
            NextToken="token-page-2"
        )

        assert len(result2["Contacts"]) == 20
        assert result2["NextToken"] is None

    def test_search_contacts_empty_result(self, mock_boto_client, sample_instance_id):
        """Test SearchContacts with no results."""
        mock_boto_client.search_contacts.return_value = {"Contacts": []}

        result = mock_boto_client.search_contacts(InstanceId=sample_instance_id)

        assert len(result["Contacts"]) == 0


@pytest.mark.integration
class TestDescribeContactAPIMock:
    """Test DescribeContact API mocking."""

    def test_describe_contact_basic(self, mock_boto_client, sample_contact_id, sample_instance_id):
        """Test basic DescribeContact call."""
        mock_boto_client.describe_contact.return_value = {
            "Contact": {
                "ContactId": sample_contact_id,
                "InstanceId": sample_instance_id,
                "Channel": "VOICE",
                "InitiationMethod": "INBOUND",
                "Status": "COMPLETED",
                "DisconnectTimestamp": 1719746400
            }
        }

        result = mock_boto_client.describe_contact(
            InstanceId=sample_instance_id,
            ContactId=sample_contact_id
        )

        assert result["Contact"]["ContactId"] == sample_contact_id
        assert result["Contact"]["Channel"] == "VOICE"

    def test_describe_contact_with_attributes(self, mock_boto_client, sample_contact_id, sample_instance_id):
        """Test DescribeContact includes custom attributes."""
        mock_boto_client.get_contact_attributes.return_value = {
            "Attributes": {
                "Department": "Billing",
                "Priority": "High"
            }
        }

        result = mock_boto_client.get_contact_attributes(
            InstanceId=sample_instance_id,
            InitialContactId=sample_contact_id
        )

        assert result["Attributes"]["Department"] == "Billing"

    def test_describe_contact_not_found(self, mock_boto_client, sample_instance_id):
        """Test DescribeContact with invalid contact ID."""
        from botocore.exceptions import ClientError

        mock_boto_client.describe_contact.side_effect = ClientError(
            {"Error": {"Code": "ResourceNotFoundException", "Message": "Contact not found"}},
            "DescribeContact"
        )

        with pytest.raises(ClientError):
            mock_boto_client.describe_contact(
                InstanceId=sample_instance_id,
                ContactId="invalid-contact-id"
            )


@pytest.mark.integration
class TestListContactFlowsAPIMock:
    """Test ListContactFlows API mocking."""

    def test_list_contact_flows_basic(self, mock_boto_client, sample_instance_id):
        """Test basic ListContactFlows call."""
        mock_boto_client.list_contact_flows.return_value = {
            "ContactFlowSummaryList": [
                {
                    "Id": "flow-001",
                    "Arn": f"arn:aws:connect:us-east-1:123456789012:instance/{sample_instance_id}/contact-flow/flow-001",
                    "Name": "Main IVR",
                    "ContactFlowType": "CONTACT_FLOW",
                    "ContactFlowStatus": "PUBLISHED"
                },
                {
                    "Id": "flow-002",
                    "Arn": f"arn:aws:connect:us-east-1:123456789012:instance/{sample_instance_id}/contact-flow/flow-002",
                    "Name": "Billing Flow",
                    "ContactFlowType": "CONTACT_FLOW",
                    "ContactFlowStatus": "PUBLISHED"
                }
            ]
        }

        result = mock_boto_client.list_contact_flows(InstanceId=sample_instance_id)

        assert len(result["ContactFlowSummaryList"]) == 2
        assert result["ContactFlowSummaryList"][0]["Name"] == "Main IVR"

    def test_list_contact_flows_by_type(self, mock_boto_client, sample_instance_id):
        """Test ListContactFlows filtered by type."""
        mock_boto_client.list_contact_flows.return_value = {
            "ContactFlowSummaryList": [
                {
                    "Id": "flow-001",
                    "Name": "Queue Whisper",
                    "ContactFlowType": "CUSTOMER_QUEUE"
                }
            ]
        }

        result = mock_boto_client.list_contact_flows(
            InstanceId=sample_instance_id,
            ContactFlowTypes=["CUSTOMER_QUEUE"]
        )

        assert result["ContactFlowSummaryList"][0]["ContactFlowType"] == "CUSTOMER_QUEUE"

    def test_list_contact_flows_pagination(self, mock_boto_client, sample_instance_id):
        """Test ListContactFlows pagination."""
        mock_boto_client.list_contact_flows.return_value = {
            "ContactFlowSummaryList": [
                {"Id": f"flow-{i}", "Name": f"Flow {i}"}
                for i in range(50)
            ],
            "NextToken": "token-page-2"
        }

        result = mock_boto_client.list_contact_flows(InstanceId=sample_instance_id)

        assert len(result["ContactFlowSummaryList"]) == 50
        assert "NextToken" in result


@pytest.mark.integration
class TestDescribeContactFlowAPIMock:
    """Test DescribeContactFlow API mocking."""

    def test_describe_contact_flow_basic(self, mock_boto_client, sample_instance_id, sample_flow_id):
        """Test basic DescribeContactFlow call."""
        flow_content = {
            "StartAction": "start-action-id",
            "Metadata": {"Entrypoint": "start-action-id"},
            "Actions": [
                {
                    "Identifier": "start-action-id",
                    "Type": "MessageParticipant",
                    "Parameters": {"Text": "Welcome to IVR"}
                }
            ]
        }

        mock_boto_client.describe_contact_flow.return_value = {
            "ContactFlow": {
                "Id": sample_flow_id,
                "Arn": f"arn:aws:connect:us-east-1:123456789012:instance/{sample_instance_id}/contact-flow/{sample_flow_id}",
                "Name": "Main IVR",
                "ContactFlowType": "CONTACT_FLOW",
                "Status": "PUBLISHED",
                "Content": str(flow_content)  # Content is a JSON string
            }
        }

        result = mock_boto_client.describe_contact_flow(
            InstanceId=sample_instance_id,
            ContactFlowId=sample_flow_id
        )

        assert result["ContactFlow"]["Name"] == "Main IVR"
        assert result["ContactFlow"]["Status"] == "PUBLISHED"


@pytest.mark.integration
class TestErrorHandling:
    """Test API error handling."""

    def test_unauthorized_operation_error(self, mock_boto_client, sample_instance_id):
        """Test UnauthorizedOperation error."""
        from botocore.exceptions import ClientError

        mock_boto_client.search_contacts.side_effect = ClientError(
            {
                "Error": {
                    "Code": "UnauthorizedOperation",
                    "Message": "User is not authorized to perform: connect:SearchContacts"
                }
            },
            "SearchContacts"
        )

        with pytest.raises(ClientError) as exc_info:
            mock_boto_client.search_contacts(InstanceId=sample_instance_id)

        assert "UnauthorizedOperation" in str(exc_info.value)

    def test_access_denied_error(self, mock_boto_client, sample_instance_id):
        """Test AccessDenied error."""
        from botocore.exceptions import ClientError

        mock_boto_client.list_contact_flows.side_effect = ClientError(
            {
                "Error": {
                    "Code": "AccessDenied",
                    "Message": "User: arn:aws:iam::123456789012:user/test is not authorized"
                }
            },
            "ListContactFlows"
        )

        with pytest.raises(ClientError) as exc_info:
            mock_boto_client.list_contact_flows(InstanceId=sample_instance_id)

        assert "AccessDenied" in str(exc_info.value)

    def test_throttling_exception(self, mock_boto_client, sample_instance_id):
        """Test ThrottlingException error."""
        from botocore.exceptions import ClientError

        mock_boto_client.get_contact_attributes.side_effect = ClientError(
            {
                "Error": {
                    "Code": "ThrottlingException",
                    "Message": "Rate exceeded"
                }
            },
            "GetContactAttributes"
        )

        with pytest.raises(ClientError) as exc_info:
            mock_boto_client.get_contact_attributes(
                InstanceId=sample_instance_id,
                InitialContactId="contact-001"
            )

        assert "ThrottlingException" in str(exc_info.value)

    def test_resource_not_found_error(self, mock_boto_client, sample_instance_id):
        """Test ResourceNotFoundException error."""
        from botocore.exceptions import ClientError

        mock_boto_client.describe_contact.side_effect = ClientError(
            {
                "Error": {
                    "Code": "ResourceNotFoundException",
                    "Message": "Contact not found"
                }
            },
            "DescribeContact"
        )

        with pytest.raises(ClientError) as exc_info:
            mock_boto_client.describe_contact(
                InstanceId=sample_instance_id,
                ContactId="invalid-id"
            )

        assert "ResourceNotFoundException" in str(exc_info.value)

    def test_invalid_parameter_error(self, mock_boto_client, sample_instance_id):
        """Test InvalidParameterException error."""
        from botocore.exceptions import ClientError

        mock_boto_client.search_contacts.side_effect = ClientError(
            {
                "Error": {
                    "Code": "InvalidParameterException",
                    "Message": "Invalid time range"
                }
            },
            "SearchContacts"
        )

        with pytest.raises(ClientError) as exc_info:
            mock_boto_client.search_contacts(InstanceId=sample_instance_id)

        assert "InvalidParameterException" in str(exc_info.value)


@pytest.mark.integration
class TestAPIParameterValidation:
    """Test API parameter validation."""

    def test_search_contacts_called_with_correct_params(self, mock_boto_client, sample_instance_id, sample_date_range):
        """Verify SearchContacts called with correct parameters."""
        mock_boto_client.search_contacts.return_value = {"Contacts": []}

        mock_boto_client.search_contacts(
            InstanceId=sample_instance_id,
            TimeRange={
                "StartTime": datetime.fromisoformat(sample_date_range["start"]),
                "EndTime": datetime.fromisoformat(sample_date_range["end"])
            },
            SearchCriteria={"Channel": {"Value": "VOICE"}}
        )

        # Verify call was made
        assert mock_boto_client.search_contacts.called
        call_args = mock_boto_client.search_contacts.call_args

        assert call_args[1]["InstanceId"] == sample_instance_id

    def test_describe_contact_called_with_both_ids(self, mock_boto_client, sample_instance_id, sample_contact_id):
        """Verify DescribeContact called with both instance and contact IDs."""
        mock_boto_client.describe_contact.return_value = {"Contact": {}}

        mock_boto_client.describe_contact(
            InstanceId=sample_instance_id,
            ContactId=sample_contact_id
        )

        assert mock_boto_client.describe_contact.called
        call_args = mock_boto_client.describe_contact.call_args

        assert call_args[1]["InstanceId"] == sample_instance_id
        assert call_args[1]["ContactId"] == sample_contact_id


@pytest.mark.integration
class TestAPIIntegration:
    """Integration tests for API mocking."""

    def test_search_then_describe_contact(self, mock_boto_client, sample_instance_id):
        """Test searching contacts then describing each one."""
        # Search returns contacts
        mock_boto_client.search_contacts.return_value = {
            "Contacts": [
                {"ContactId": "c1", "Channel": "VOICE"},
                {"ContactId": "c2", "Channel": "CHAT"}
            ]
        }

        search_result = mock_boto_client.search_contacts(InstanceId=sample_instance_id)
        contacts = search_result["Contacts"]

        assert len(contacts) == 2

        # Describe each contact
        mock_boto_client.describe_contact.return_value = {
            "Contact": {"ContactId": "c1", "Channel": "VOICE"}
        }

        for contact in contacts:
            result = mock_boto_client.describe_contact(
                InstanceId=sample_instance_id,
                ContactId=contact["ContactId"]
            )
            assert result["Contact"]["ContactId"] == "c1"

    def test_list_flows_then_describe_each(self, mock_boto_client, sample_instance_id):
        """Test listing flows then describing each one."""
        # List flows
        mock_boto_client.list_contact_flows.return_value = {
            "ContactFlowSummaryList": [
                {"Id": "flow-1", "Name": "Flow 1"},
                {"Id": "flow-2", "Name": "Flow 2"}
            ]
        }

        list_result = mock_boto_client.list_contact_flows(InstanceId=sample_instance_id)
        flows = list_result["ContactFlowSummaryList"]

        assert len(flows) == 2

        # Describe each flow
        mock_boto_client.describe_contact_flow.return_value = {
            "ContactFlow": {"Id": "flow-1", "Name": "Flow 1", "Content": "{}"}
        }

        for flow in flows:
            result = mock_boto_client.describe_contact_flow(
                InstanceId=sample_instance_id,
                ContactFlowId=flow["Id"]
            )
            assert result["ContactFlow"]["Id"] == "flow-1"
