# GUI Test Plan — connectTools Streamlit App

**Last Updated:** 2026-06-30  
**Scope:** Full end-to-end testing of all 11 pages and cross-page workflows  
**Assumption:** Valid AWS credentials configured; test against real or mock Connect instance

---

## 1. Profile Management (Cross-Page)

### 1.1 Profile Creation & Storage
- [ ] Add new profile with all required fields (display name, instance ID, region)
- [ ] Verify profile saved to `ct_config` JSON file in correct structure
- [ ] Verify profile accessible in profile selector on all pages after creation
- [ ] Add profile with minimal fields (empty display name → defaults to profile name)
- [ ] Add profile with log group override → verify saved to both profile config and ct_config
- [ ] Attempt to save profile with empty instance ID → should reject or warn

### 1.2 Profile Switching
- [ ] Switch profiles in sidebar → all page state resets
- [ ] Switch profiles → downstream pages reflect new instance ID/region defaults
- [ ] Verify last used profile persists on app reload
- [ ] Switch profiles mid-flow (e.g., during Contact Search) → form clears, new defaults applied
- [ ] Delete profile → verify removed from selector; can be re-added

### 1.3 Credential Refresh
- [ ] Expired credential (red 🔴) → inline refresh form appears
- [ ] Edit individual credential fields (access key, secret, token) → verify saved to `~/.aws/credentials`
- [ ] Credential refresh → downstream pages immediately use new creds (no app restart required)
- [ ] Invalid credential format → error message, not saved

---

## 2. Page: Credentials (🔑)

### 2.1 IAM Identity Center (Option 2) Paste
- [ ] Paste valid Option 2 block (multi-line) → parsed and saved to `~/.aws/credentials`
- [ ] Profile name extracted correctly from block
- [ ] Invalid paste format → error message, not saved
- [ ] Empty paste → graceful no-op, no error

### 2.2 Manual Credential Entry
- [ ] Add credential via form (profile name, access key, secret, optional token)
- [ ] Credential written to `~/.aws/credentials` in INI format
- [ ] Subsequent AWS calls use new credential
- [ ] Token-less credential (access key + secret) works for calls
- [ ] Session token provided → all three fields stored and used

### 2.3 Profile List & Status
- [ ] List all saved profiles with display name, instance ID, region
- [ ] Show credential status per profile (🟢 valid / 🔴 expired)
- [ ] Click profile → navigate to Credentials page and auto-select in sidebar
- [ ] Verify expiration logic (credential STS call or metadata check)

### 2.4 Credential Validation & Error Handling
- [ ] Try to use expired credential on downstream page → reauthenticate prompt, or graceful error
- [ ] Try to use invalid instance ID with valid credential → AWS error message shown
- [ ] Try to use valid credential but missing IAM permissions → API error shown (e.g., "UnauthorizedOperation")

---

## 3. Page: Contact Search (🔎)

### 3.1 Filter Form
- [ ] Date range form (start, end) → required validation
- [ ] Channel dropdown (VOICE, CHAT, EMAIL, TASK) → single select
- [ ] Queue ID/name autocomplete → loads from instance
- [ ] Agent ID/username autocomplete → loads from instance
- [ ] Initiation method (INBOUND, OUTBOUND, CALLBACK, API, TRANSFER) → single select
- [ ] Custom attribute filter (key=value, repeatable) → add/remove rows
- [ ] All filters optional except date range

### 3.2 Search Execution
- [ ] Submit form → SearchContacts API call with filters
- [ ] Results show in paginated table (contact ID, channel, agent, queue, duration, initiated, disconnected)
- [ ] 2s sleep between pages observed (0.5 TPS throttle)
- [ ] Large time range (30+ days) → slow but completes
- [ ] No results → "No contacts found" message
- [ ] Export button (CSV/JSON) → file generated, link provided for download

### 3.3 Navigation to Contact Investigator
- [ ] Click "Investigate →" on result row → navigate to Contact Investigator page
- [ ] Contact ID pre-filled in Contact Investigator form
- [ ] Profile preserved (instance ID, region)

### 3.4 Error Handling
- [ ] Invalid date range (end < start) → validation error
- [ ] Very large result set (1000+) → shows count, results paginated
- [ ] API throttling (too many requests too fast) → graceful backoff or error message
- [ ] Missing queue ID (stale reference) → API returns error, shown to user

---

## 4. Page: Contact Investigator (🔍)

### 4.1 Form & Section Selection
- [ ] Contact ID input required
- [ ] Instance ID and region pre-populated from profile
- [ ] Section checkboxes: Overview, Timeline, Lambda, Recordings, Logs
- [ ] "All" checkbox → selects all sections
- [ ] Transcript checkbox appears when Timeline selected
- [ ] URL expiry field (for Recordings)
- [ ] Default sections: Overview + Timeline (if none checked)

### 4.2 Overview Section
- [ ] Contact metadata (channel, initiation method, duration, initiated, disconnected, disconnect reason)
- [ ] Customer endpoint (phone or email)
- [ ] Queue and agent names resolved
- [ ] Custom attributes displayed as key-value table
- [ ] Contact Lens available/unavailable status
- [ ] Contact references (e.g., previous contact ID) shown if available

### 4.3 Timeline Section
- [ ] Events displayed in chronological order
- [ ] Flow transitions, queue assignments, agent assignments
- [ ] Contact Lens transcript (if available and `--transcript` enabled)
- [ ] Sentiment displayed if Lens data available
- [ ] "Expired (>24h)" handling → graceful message instead of API error

### 4.4 Lambda Section
- [ ] Lambda invocations listed with invocation metadata
- [ ] Function ARN, function name, status (success/failure/timeout)
- [ ] Response shown (if captured in logs)
- [ ] Error messages displayed
- [ ] Lambda logs sub-section (if `--lambda-logs` enabled) → CW logs fetched for ±30s window

### 4.5 Recordings Section
- [ ] Recording URL generated (if instance has S3 bucket configured)
- [ ] URL expiry respected (default or custom)
- [ ] Multiple recordings if contact has multiple channels
- [ ] Error if no recordings configured → graceful message

### 4.6 Logs Section
- [ ] Raw CloudWatch logs displayed
- [ ] Log entries grouped by source (Connect, Lambda, etc.)
- [ ] JSON export option available
- [ ] Logs saved to `~/.connecttools/ContactInvestigator/<contact-id>_logs.json`

### 4.7 Tabbed Output
- [ ] Tabs created for each requested section
- [ ] Active tab shows results
- [ ] Switching tabs doesn't re-fetch data
- [ ] Results persisted for session

### 4.8 Error Handling
- [ ] Invalid contact ID → API error message shown
- [ ] Contact >24h old and Lens requested → graceful degradation (skip Lens, show other sections)
- [ ] Missing IAM permissions → API error shown (e.g., "AccessDenied")

---

## 5. Page: Contact Diff (↔️)

### 5.1 Form
- [ ] Two contact ID inputs (A and B)
- [ ] Instance ID and region from profile
- [ ] "Show all attributes" checkbox → toggle display of differing vs. all
- [ ] Submit → fetches both contacts and displays diffs

### 5.2 Core Metadata Diff
- [ ] Channel, initiation method, queue, agent, duration, initiated, disconnected, disconnect reason
- [ ] All fields always shown
- [ ] Differing fields highlighted
- [ ] Matching fields shown as "✓ Match" or similar

### 5.3 Attributes Diff
- [ ] By default, only differing attributes shown
- [ ] Matching attributes hidden unless "Show all attributes" enabled
- [ ] Missing attributes on one side shown as "[absent]" (dimmed)
- [ ] Custom attributes compared correctly

### 5.4 Contact Lens Diff
- [ ] Status, turn count, sentiment (agent/customer)
- [ ] Categories, issues, post-contact summary
- [ ] Lens status normalized for age (>24h shows as "Expired (>24h)")
- [ ] All fields shown

### 5.5 JSON Output
- [ ] Diff available as JSON (exportable)
- [ ] Raw contact data included
- [ ] Per-field match flags included

### 5.6 Error Handling
- [ ] Invalid contact ID A or B → error shown
- [ ] Same contact ID for both → warning, no diff shown
- [ ] Different instances → validation or error (both must be in same instance)

---

## 6. Page: Lambda Errors (⚡)

### 6.1 Filter Form
- [ ] Function name input (case-insensitive substring or full ARN)
- [ ] Time window selection:
  - [ ] `--last 24h` (default)
  - [ ] `--last <duration>` (e.g., 4h, 7d, 30m)
  - [ ] `--start` / `--end` date range
  - [ ] Preset periods (today, yesterday, this-week, this-month)
- [ ] Instance ID and region from profile

### 6.2 Error Aggregation
- [ ] Errors grouped by error type
- [ ] Frequency count per error type (most common first)
- [ ] Contact IDs listed per error (up to 15 in human view; all in CSV/JSON)
- [ ] Timestamp of first/last occurrence

### 6.3 Output Modes
- [ ] Human-readable (formatted table with truncated contact lists)
- [ ] CSV export → columns: timestamp, contact_id, function_name, function_arn, flow_name, result, error_type
- [ ] JSON export → full structure with all contact IDs

### 6.4 Error Handling
- [ ] Function not found in logs → "No errors found" message
- [ ] Time window too far in past (>3 months) → API error or graceful message
- [ ] Invalid function name (not a substring of any ARN) → no matches, show suggestions if possible

---

## 7. Page: Flow Analyze (🔬)

### 7.1 Source Selection
- [ ] Load from instance by name (dropdown or search)
- [ ] Load from instance by ID (if known)
- [ ] Load from uploaded JSON file
- [ ] Accept both `export_flow.py` envelope format and raw flow JSON

### 7.2 Analysis Mode
- [ ] "Scan + Optimize" (default) → runs both passes
- [ ] "Scan only" → errors only
- [ ] "Optimize only" → best-practice suggestions only

### 7.3 Scan Findings
- [ ] Broken start (START block missing or invalid)
- [ ] Broken target (transition references non-existent block)
- [ ] Dead end (block with no outgoing transitions)
- [ ] Missing Lambda ARN (Invoke Lambda without ARN)
- [ ] Missing error branch (GetUserInput or Lambda without error handler)
- [ ] Missing default (branching without default transition)
- [ ] Unreachable blocks (no path from START)
- [ ] Missing queue (Set Queue references non-existent queue)
- [ ] All flagged as ERROR or WARN appropriately

### 7.4 Optimize Suggestions
- [ ] Menu depth > 5 levels
- [ ] GetUserInput without error handler
- [ ] Transfer without agent-available check
- [ ] Missing hours-of-operation check (if applicable)
- [ ] Flow > 40 blocks
- [ ] Back-to-back Lambda calls
- [ ] Duplicate prompt text in 3+ blocks

### 7.5 Output Modes
- [ ] Summary table (all flows, issue counts)
- [ ] Detail view per flow (block-by-block breakdown)
- [ ] CSV export (scan issues with row per issue)
- [ ] JSON export (full structure)

### 7.6 Instance Batch Mode
- [ ] "All flows" option → analyzes all flows in instance
- [ ] Shows summary table with counts
- [ ] Detail view toggleable per flow

### 7.7 Error Handling
- [ ] Invalid flow name → list matching flows, no auto-select
- [ ] Multiple matching flows → list and prompt for selection
- [ ] Missing IAM permission → API error shown
- [ ] Malformed flow JSON → parse error shown

---

## 8. Page: Flow Check (↔️)

### 8.1 Configuration Form
- [ ] Source A: instance (name, ID, or region)
- [ ] Source B: instance (name, ID, or region) or uploaded file
- [ ] Comparison mode:
  - [ ] "Quick (hash)" → fast, detects changes but not details
  - [ ] "Detailed (diff)" → shows per-block changes
  - [ ] "Full inventory" → list all flows with size, block count, etc.

### 8.2 Quick Hash Mode
- [ ] Computes hash of flow content
- [ ] Compares hashes between sources
- [ ] Shows "Identical" or "Different" status per flow
- [ ] Fast, minimal API calls

### 8.3 Detailed Diff Mode
- [ ] Shows added blocks, removed blocks, modified blocks
- [ ] Per-block parameter diffs
- [ ] Transition changes highlighted
- [ ] Useful for migration validation

### 8.4 Full Inventory Mode
- [ ] Lists all flows with metadata (ID, name, type, block count, size, publish status)
- [ ] CSV/JSON export
- [ ] Can compare inventory across instances/regions

### 8.5 Output
- [ ] Human-readable table
- [ ] CSV export → flow name, type, status, hash/diff, differences count
- [ ] JSON export → full structure

### 8.6 Error Handling
- [ ] Invalid instance ID A or B → API error shown
- [ ] Different flow versions (A has flow, B doesn't) → clearly marked as missing/extra
- [ ] Timeout on large instance (1000+ flows) → graceful timeout message or async option

---

## 9. Page: Flow Map (🗺️)

### 9.1 Cache Generation
- [ ] "Build/Refresh Flow Cache" button → fetches all flows from instance
- [ ] Generates local cache (JSON map of all flow metadata, attributes, etc.)
- [ ] Progress indicator during fetch
- [ ] Completion message with cache size, flow count, last updated

### 9.2 Attribute Reference
- [ ] Auto-generated HTML document listing all attributes used across flows
- [ ] Attributes grouped or searchable
- [ ] Per-attribute usage count (how many flows reference it)
- [ ] Links to flows that use each attribute
- [ ] Download as HTML file

### 9.3 Scenario Template
- [ ] Auto-generated JSON template for new contact scenarios
- [ ] Includes all custom attributes discovered in flows
- [ ] Shows example values or placeholders
- [ ] Download as JSON file

### 9.4 Flow Map JSON
- [ ] JSON dump of all flows with metadata
- [ ] Includes all flow types: CONTACT_FLOW, CUSTOMER_QUEUE, CUSTOMER_HOLD, CUSTOMER_WHISPER, AGENT_HOLD, AGENT_WHISPER, OUTBOUND_WHISPER, AGENT_TRANSFER, QUEUE_TRANSFER, CAMPAIGN
- [ ] Per-flow: ID, name, type, block count, custom attributes used
- [ ] Suitable for Flow Replay and other downstream tools
- [ ] Download as JSON file

### 9.5 Error Handling
- [ ] API throttling (ListContactFlows paginated) → progress bar, graceful handling
- [ ] Missing IAM permissions → error shown with required permissions
- [ ] Very large instance (10000+ flows) → slow but completes
- [ ] Cache file corruption → option to rebuild

---

## 10. Page: Flow Charts (📊)

### 10.1 Source Selection
- [ ] Uses cached flows from Flow Map (must generate cache first)
- [ ] If no cache exists → link to Flow Map page with message

### 10.2 Flow Selection
- [ ] Multi-select checkboxes for flows from cache
- [ ] Search/filter by flow name
- [ ] "Select All" / "Deselect All" buttons
- [ ] Shows count of selected flows

### 10.3 Chart Export Format
- [ ] Format options: HTML, PDF, or both
- [ ] HTML → Cytoscape.js interactive diagram (node sizing, text wrapping, edge labels)
- [ ] PDF → rendered diagram via Playwright or similar

### 10.4 Export Execution
- [ ] Click "Generate & Download" → creates diagrams
- [ ] Progress indicator (especially for PDF generation, slower)
- [ ] Results packaged in ZIP file (if multiple flows or both formats)
- [ ] Single flow + single format → direct download (HTML or PDF)
- [ ] ZIP includes manifest or README with legend

### 10.5 HTML Features
- [ ] Colors panel with 4 preset themes
- [ ] Per-node-type color picker
- [ ] Auto text contrast adjustment
- [ ] Zoom, pan, fit-to-view controls
- [ ] Click node for details (block type, parameters)
- [ ] Edge labels show conditions/error types

### 10.6 PDF Features
- [ ] Rendered flowchart with node shapes and edges
- [ ] Legend showing node types (rectangle, diamond, oval)
- [ ] Fit-to-page scaling
- [ ] Page breaks if diagram very large

### 10.7 Error Handling
- [ ] No flows selected → validation error
- [ ] PDF generation timeout → graceful error or retry
- [ ] Cache missing or stale → prompt to rebuild via Flow Map

---

## 11. Page: Flow Replay (🎬)

### 11.1 Contact Selection
- [ ] Contact ID input
- [ ] Instance ID and region from profile
- [ ] Optional: date range filter (to narrow CloudWatch log search)

### 11.2 Flow Path Reconstruction
- [ ] Parses CloudWatch logs to extract flow transitions
- [ ] Reconstructs ordered sequence of flows for contact
- [ ] Handles re-entry into flows, queues, transfers
- [ ] Includes all flow types (whisper, queue, hold, transfer, main)

### 11.3 Interactive Diagram
- [ ] Displays flow path as Cytoscape.js diagram
- [ ] Nodes represent flows or flow events
- [ ] Edges show transitions with timing/status
- [ ] Click node for details (flow name, entry/exit time, attributes)
- [ ] Timeline view option (chronological event list)

### 11.4 Export Options
- [ ] Full-screen button → zoomed view
- [ ] PDF export → rendered diagram with timeline
- [ ] JSON export → raw flow sequence and metadata

### 11.5 Error Handling
- [ ] Contact ID not found in logs → "No flow events found"
- [ ] Very old contact (>24h for some data) → partial results, clear message
- [ ] Contact in queue for >1h → queue wait shown correctly
- [ ] Cross-flow transfers → correctly linked

---

## 12. Page: Log Insights (📈)

### 12.1 Query Management
- [ ] Load saved queries from `queries/` directory (`.sql` files)
- [ ] Query editor (textarea or code editor)
- [ ] Save query with name
- [ ] Save As (new name)
- [ ] Delete saved query

### 12.2 Query Execution
- [ ] Run query button → executes against selected log group
- [ ] Variable substitution: `{PLACEHOLDER}` detected and prompt for input
- [ ] Relative time window:
  - [ ] "Last 24h", "Last 7d", "Last 30d"
  - [ ] Duration input (e.g., "4h", "7d", "30m")
- [ ] Absolute time window (start/end date)
- [ ] Log group auto-discovered from instance; override with input

### 12.3 Results
- [ ] Display as dataframe (sortable, paginated)
- [ ] Raw log events shown if applicable
- [ ] Results count
- [ ] Query execution time

### 12.4 Export
- [ ] Excel export (.xlsx) with styled header row, auto-fitted columns
- [ ] CSV export (if needed)
- [ ] JSON export
- [ ] Download link provided

### 12.5 Query Discovery
- [ ] "Discover" popover shows available log groups
- [ ] Shows log group name and count of log streams
- [ ] Click to auto-populate log group field

### 12.6 Error Handling
- [ ] Invalid CloudWatch Logs Insights query syntax → error message
- [ ] Missing log group → offer list of available groups
- [ ] Query timeout (running too long) → stop button + graceful timeout message
- [ ] No results → "No matching log events" message
- [ ] Missing IAM permissions → specific permission error shown

---

## 13. Cross-Page Navigation & State

### 13.1 Navigation Flow
- [ ] Contact Search → Investigate → Contact Investigator (with contact ID pre-filled)
- [ ] Contact Diff from Contact Investigator (if applicable)
- [ ] Flow Analyze from Contact Investigator (if flow name available)
- [ ] Flow Map → Flow Charts (flow cache available)
- [ ] All page transitions preserve profile context (instance, region)

### 13.2 Session State
- [ ] Profile selection persists across pages
- [ ] Profile-specific defaults (instance ID, region) applied on page load
- [ ] Form state cleared on profile switch
- [ ] Navigation history (back button behavior)

### 13.3 Sidebar Behavior
- [ ] Sidebar always shows profile selector
- [ ] Page radio buttons show current page
- [ ] Sidebar collapse/expand behavior
- [ ] Tooltips display for each page

---

## 14. Data Validation & Error Handling

### 14.1 Input Validation
- [ ] Required fields validation (date range, contact ID, instance ID, etc.)
- [ ] Date range validation (start < end)
- [ ] UUID validation (contact ID, flow ID, etc.)
- [ ] ARN validation (if ARN input expected)
- [ ] Numeric field validation (duration, count, timeout, etc.)

### 14.2 API Error Handling
- [ ] UnauthorizedOperation → "Missing IAM permission" with specific action shown
- [ ] AccessDenied → "Access denied" with role/policy hint
- [ ] ResourceNotFoundException → "Resource not found" with ID shown
- [ ] ServiceUnavailable → "AWS service unavailable, try again" with retry option
- [ ] ThrottlingException → "Rate limited, waiting..." with exponential backoff

### 14.3 Network/Timeout Handling
- [ ] Connection timeout → graceful error message
- [ ] Partial results (if pagination interrupted) → show what was retrieved, offer retry
- [ ] Retry logic with exponential backoff for transient failures
- [ ] User cancel option during long-running operations

### 14.4 File I/O Error Handling
- [ ] File not found (uploaded file) → clear error message
- [ ] Invalid JSON file → parsing error shown
- [ ] Insufficient disk space for export → error shown before attempting download
- [ ] Permission denied on writing to cache/log files → error shown

---

## 15. Performance & Load Testing

### 15.1 Search Performance
- [ ] Contact Search with 30-day range → completes in <5min (with 2s sleep between pages)
- [ ] Large result set (1000+ contacts) → pagination works smoothly
- [ ] Filter application (channel, queue, agent) → no significant slowdown

### 15.2 Flow Operations Performance
- [ ] Flow Analyze on all flows (100+) → completes in <2min
- [ ] Flow Replay with 100+ flow transitions → diagram renders smoothly
- [ ] Flow Charts PDF generation (10+ flows) → completes in <1min per flow

### 15.3 Log Insights Performance
- [ ] Query on 7-day window → completes in <30s
- [ ] Query with many results (10000+) → pagination handles gracefully
- [ ] Excel export (5000 rows) → completes in <10s

### 15.4 Memory Usage
- [ ] App memory stable over multiple page navigations
- [ ] Large result sets (5000+ rows) don't cause memory spike
- [ ] Cached flows (1000+) stored efficiently in session state

---

## 16. UI/UX & Accessibility

### 16.1 Form Design
- [ ] Form labels clear and consistent
- [ ] Required fields marked (asterisk or visual indicator)
- [ ] Input placeholders helpful
- [ ] Error messages clear and actionable
- [ ] Success messages confirm actions

### 16.2 Tables & Data Display
- [ ] Sortable column headers (where applicable)
- [ ] Pagination clear (page number, "next/prev" buttons)
- [ ] Column widths appropriate (no truncation unless needed)
- [ ] Row highlighting on hover
- [ ] Empty states shown clearly ("No data found" rather than blank)

### 16.3 Code/JSON Display
- [ ] JSON syntax highlighted
- [ ] Copy-to-clipboard buttons available
- [ ] Collapsible sections for long content
- [ ] Monospace font for readability

### 16.4 Dark Mode & Theming
- [ ] App respects Streamlit theme (light/dark)
- [ ] Colors accessible (WCAG AA contrast ratio)
- [ ] Flow diagram colors readable in both light and dark modes

### 16.5 Responsive Design
- [ ] App usable on large monitors (2560px wide)
- [ ] App usable on smaller screens (1024px wide)
- [ ] Sidebar collapsible on small screens
- [ ] Tables don't horizontally scroll excessively

---

## 17. Documentation & Help

### 17.1 In-App Help
- [ ] Page tooltips on navigation menu
- [ ] Field-level hints/placeholders
- [ ] Error messages explain what went wrong and suggest next steps
- [ ] Links to external documentation (e.g., AWS docs) where relevant

### 17.2 README
- [ ] Setup instructions clear
- [ ] Dependencies listed
- [ ] Known limitations documented
- [ ] Screenshot or GIF showing typical workflow

---

## Test Execution Priority

### High Priority (Phase 1)
- [ ] Profile management (add, switch, save)
- [ ] Credentials page (paste, add, validate)
- [ ] Contact Search (filters, results, navigation to Investigator)
- [ ] Contact Investigator (all sections, tabbed output)
- [ ] API error handling (throttling, permissions, timeouts)

### Medium Priority (Phase 2)
- [ ] Contact Diff (side-by-side comparison)
- [ ] Flow Analyze (scan, optimize, detail views)
- [ ] Flow Check (hash, detailed, inventory)
- [ ] Lambda Errors (grouping, export)
- [ ] Log Insights (query, export, variable substitution)

### Lower Priority (Phase 3)
- [ ] Flow Map (cache generation, attribute reference)
- [ ] Flow Charts (HTML, PDF, ZIP export)
- [ ] Flow Replay (diagram reconstruction, timing)
- [ ] Performance/load testing
- [ ] UI/UX polish
- [ ] Accessibility testing

---

## Test Environment Requirements

- **AWS:** IAM Identity Center configured for credential pasting; test instance with sample contacts, flows, queues
- **Local:** Python 3.8+, Streamlit installed, test profiles in `~/.aws/credentials`
- **Data:** Sample contact IDs, flow names, queue IDs for manual testing
- **Tools:** Browser console (F12) for network inspection; CloudWatch Logs for log verification

---

## Test Data & Fixtures

### Fixture Files Structure

Create `tests/fixtures/` directory with:

```
tests/
├── fixtures/
│   ├── profiles.json           # Pre-configured test profiles
│   ├── contacts.json           # Sample contact data
│   ├── flows.json              # Sample flow definitions
│   ├── errors.json             # Sample Lambda error logs
│   └── queries.sql             # Sample Log Insights queries
├── test_profiles.py            # Profile management tests
├── test_credentials.py         # Credential validation tests
├── test_forms.py               # Form validation tests
├── test_api_mocks.py           # Mocked AWS API responses
├── test_data_parsing.py        # Data parsing/transformation tests
└── conftest.py                 # pytest configuration & shared fixtures
```

### Test Profiles (fixtures/profiles.json)

```json
{
  "test-prod": {
    "display_name": "Production Test Instance",
    "instance_id": "12345678-1234-1234-1234-123456789012",
    "region": "us-east-1",
    "log_group": "/aws/connect/prod-instance",
    "added_at": "2026-06-30T00:00:00+00:00"
  },
  "test-dev": {
    "display_name": "Development Test Instance",
    "instance_id": "87654321-4321-4321-4321-210987654321",
    "region": "us-west-2",
    "log_group": "/aws/connect/dev-instance",
    "added_at": "2026-06-30T00:00:00+00:00"
  }
}
```

### Sample Contacts (fixtures/contacts.json)

```json
{
  "voice_completed": {
    "contact_id": "contact-001-voice-completed",
    "instance_id": "12345678-1234-1234-1234-123456789012",
    "channel": "VOICE",
    "initiation_method": "INBOUND",
    "status": "COMPLETED",
    "queue": "support-queue-1",
    "queue_id": "queue-001",
    "agent": "john.doe",
    "agent_id": "agent-001",
    "duration_seconds": 480,
    "initiated_timestamp": "2026-06-30T10:00:00Z",
    "disconnected_timestamp": "2026-06-30T10:08:00Z",
    "disconnect_reason": "CUSTOMER_DISCONNECT",
    "customer_endpoint": "+1-555-0100",
    "attributes": {
      "Department": "Billing",
      "Priority": "Normal",
      "Account ID": "ACC-12345"
    }
  },
  "chat_callback": {
    "contact_id": "contact-002-chat-callback",
    "instance_id": "12345678-1234-1234-1234-123456789012",
    "channel": "CHAT",
    "initiation_method": "CALLBACK",
    "status": "COMPLETED",
    "queue": "support-queue-2",
    "queue_id": "queue-002",
    "agent": "jane.smith",
    "agent_id": "agent-002",
    "duration_seconds": 720,
    "initiated_timestamp": "2026-06-30T09:00:00Z",
    "disconnected_timestamp": "2026-06-30T09:12:00Z",
    "disconnect_reason": "AGENT_DISCONNECT",
    "customer_endpoint": "customer@example.com",
    "attributes": {
      "Department": "Tech Support",
      "Priority": "High",
      "Issue": "Login Problem"
    }
  },
  "email_transfer": {
    "contact_id": "contact-003-email-transfer",
    "instance_id": "12345678-1234-1234-1234-123456789012",
    "channel": "EMAIL",
    "initiation_method": "INBOUND",
    "status": "COMPLETED",
    "queue": "escalation-queue",
    "queue_id": "queue-003",
    "agent": "supervisor",
    "agent_id": "agent-003",
    "duration_seconds": 300,
    "initiated_timestamp": "2026-06-30T11:00:00Z",
    "disconnected_timestamp": "2026-06-30T11:05:00Z",
    "disconnect_reason": "TRANSFER_TO_AGENT",
    "customer_endpoint": "customer2@example.com",
    "attributes": {
      "Department": "Escalations",
      "Priority": "Urgent"
    }
  },
  "voice_old_no_lens": {
    "contact_id": "contact-004-old-no-lens",
    "instance_id": "12345678-1234-1234-1234-123456789012",
    "channel": "VOICE",
    "initiation_method": "INBOUND",
    "status": "COMPLETED",
    "queue": "support-queue-1",
    "queue_id": "queue-001",
    "agent": "john.doe",
    "agent_id": "agent-001",
    "duration_seconds": 600,
    "initiated_timestamp": "2026-06-01T10:00:00Z",
    "disconnected_timestamp": "2026-06-01T10:10:00Z",
    "disconnect_reason": "CUSTOMER_DISCONNECT",
    "customer_endpoint": "+1-555-0101",
    "attributes": {
      "Department": "Billing",
      "Account ID": "ACC-67890"
    },
    "note": "Contact >24h old, no Lens data available"
  }
}
```

### Sample Flows (fixtures/flows.json)

```json
{
  "main-ivr-good": {
    "flow_id": "flow-001-good",
    "name": "Main IVR",
    "type": "CONTACT_FLOW",
    "blocks": 12,
    "status": "PUBLISHED",
    "attributes": [
      "Department",
      "Priority",
      "Transfer Target"
    ],
    "issues": {
      "scan": [],
      "optimize": [
        "Menu depth is 3 levels (good)"
      ]
    }
  },
  "billing-flow-errors": {
    "flow_id": "flow-002-errors",
    "name": "Billing Flow",
    "type": "CONTACT_FLOW",
    "blocks": 18,
    "status": "PUBLISHED",
    "attributes": [
      "AccountID",
      "BillingIssue"
    ],
    "issues": {
      "scan": [
        {
          "type": "broken_target",
          "block_id": "block-005",
          "message": "Transition references non-existent block 'payment-menu-old'"
        },
        {
          "type": "missing_error_branch",
          "block_id": "block-008",
          "message": "GetUserInput lacks error handler"
        }
      ],
      "optimize": [
        "Flow contains 18 blocks (exceeds recommended 15)",
        "Back-to-back Lambda calls in blocks 010→011"
      ]
    }
  },
  "transfer-queue-whisper": {
    "flow_id": "flow-003-whisper",
    "name": "Transfer Queue Whisper",
    "type": "CUSTOMER_QUEUE",
    "blocks": 5,
    "status": "PUBLISHED",
    "attributes": [
      "TransferReason"
    ],
    "issues": {
      "scan": [],
      "optimize": []
    }
  }
}
```

### Sample Lambda Errors (fixtures/errors.json)

```json
{
  "errors": [
    {
      "timestamp": "2026-06-30T14:30:15Z",
      "contact_id": "contact-001-voice-completed",
      "function_name": "auth-validator",
      "function_arn": "arn:aws:lambda:us-east-1:123456789012:function:auth-validator",
      "flow_name": "Main IVR",
      "result": "FAILURE",
      "error_type": "TimeoutError",
      "error_message": "Task timed out after 30 seconds"
    },
    {
      "timestamp": "2026-06-30T14:35:42Z",
      "contact_id": "contact-002-chat-callback",
      "function_name": "auth-validator",
      "function_arn": "arn:aws:lambda:us-east-1:123456789012:function:auth-validator",
      "flow_name": "Billing Flow",
      "result": "FAILURE",
      "error_type": "TimeoutError",
      "error_message": "Task timed out after 30 seconds"
    },
    {
      "timestamp": "2026-06-30T14:40:10Z",
      "contact_id": "contact-003-email-transfer",
      "function_name": "payment-processor",
      "function_arn": "arn:aws:lambda:us-east-1:123456789012:function:payment-processor",
      "flow_name": "Billing Flow",
      "result": "FAILURE",
      "error_type": "InvocationError",
      "error_message": "Missing required parameter: amount"
    }
  ]
}
```

### Sample Log Insights Queries (queries/)

**queries/CID_Search_GM.sql**
```sql
fields @timestamp, contactId, eventType, @message
| filter contactId = '{CONTACT_ID}'
| stats count() by eventType
```

**queries/Lambda_Errors.sql**
```sql
fields @timestamp, contactId, functionName, result, @message
| filter functionName like '{FUNCTION_NAME}' and ispresent(result)
| filter result = 'FAILURE'
| stats count() as error_count by functionName
```

**queries/Queue_Wait_Times.sql**
```sql
fields @timestamp, contactId, eventType, queueName, waitTime
| filter eventType = 'QUEUE_ASSIGNMENT'
| stats avg(waitTime) as avg_wait, max(waitTime) as max_wait by queueName
```

### Test Credentials (in ~/.aws/credentials)

```ini
[test-prod]
aws_access_key_id = AKIAIOSFODNN7EXAMPLE
aws_secret_access_key = wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY

[test-dev]
aws_access_key_id = AKIAIOSFODNN7EXAMPLE2
aws_secret_access_key = wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY2
```

### Sample Time Ranges

- **1-day:** 2026-06-29 to 2026-06-30 (recent data)
- **7-day:** 2026-06-24 to 2026-06-30 (typical analysis window)
- **30-day:** 2026-06-01 to 2026-06-30 (monthly metrics)
- **old-data:** 2026-05-01 to 2026-05-31 (contacts >24h for Lens testing)

---

## Automatable Tests & Framework

### Test Categories

#### ✅ Fully Automatable (pytest + fixtures, no real AWS)

1. **Profile Management (test_profiles.py)**
   - Load/save profile to JSON
   - Profile name validation
   - Required field validation
   - Profile selector sorting
   - Log group fallback logic (profile vs ct_config)

2. **Credential Parsing (test_credentials.py)**
   - Parse IAM Identity Center Option 2 block
   - Extract profile name, access key, secret, token
   - INI format validation for ~/.aws/credentials
   - Invalid block format → error handling
   - Empty input → no-op behavior

3. **Form Validation (test_forms.py)**
   - Date range validation (start < end)
   - UUID format validation (contact ID, flow ID)
   - ARN format validation
   - Required field detection
   - Numeric field bounds (timeout, duration)
   - Email/phone format validation
   - Custom attribute key=value parsing

4. **Data Parsing & Transformation (test_data_parsing.py)**
   - Parse Contact Lens transcript
   - Extract lambda errors from CloudWatch logs
   - Parse Contact Lens sentiment scores
   - Normalize Lens status ("Expired (>24h)")
   - Parse flow JSON (both envelope and raw format)
   - Extract flow attributes from flow JSON
   - Build flow inventory (ID, name, blocks, type)

5. **Export Format Generation (test_export.py)**
   - Generate CSV (headers, escaping, quoting)
   - Generate JSON (nested structures, datetime serialization)
   - Generate Excel (.xlsx) with styled headers
   - CSV round-trip (write → read → validate)
   - JSON round-trip (serialize → deserialize → validate)

6. **State Management (test_state.py)**
   - Profile switching clears form state
   - Last profile persists in session state
   - Form defaults applied on page load
   - Sidebar selection matches current page
   - Navigation history state

7. **Utility Functions (test_utils.py)**
   - Contact ID normalization
   - Flow name case-insensitive matching
   - Time window calculation (last 7d, etc.)
   - Relative date parsing ("today", "last-week")
   - Log group name construction
   - Error message formatting

#### ⚠️ Partially Automatable (mocked AWS, mock HTTP)

1. **API Mocking (test_api_mocks.py)** — mock boto3 clients with real response structures
   - SearchContacts → mock paginated results
   - DescribeContact → mock all sections (overview, timeline, lens)
   - ListContactFlows → mock paginated flows
   - GetMetricDataV2 → mock metrics
   - FilterLogEvents → mock log events
   - Verify correct parameters passed to boto3
   - Verify error handling (UnauthorizedOperation, ThrottlingException, etc.)

2. **Streamlit Widget Interaction (test_ui_mock.py)** — use streamlit.testing.v1
   - Form submission simulation
   - Tab switching
   - Dropdown selection
   - Multi-select checkbox
   - Radio button selection
   - File upload simulation
   - Assert rendered output contains expected text/tables

3. **Page Navigation (test_navigation.py)** — mock page transitions
   - Click "Investigate →" → verify redirect to Contact Investigator
   - Verify contact ID pre-filled
   - Verify profile context preserved
   - Verify form reset on page load

#### ❌ Manual Testing Only (real AWS, live UI)

1. **Real AWS API Calls**
   - Real credential validation
   - Real SearchContacts throttling behavior
   - Real Contact Lens data (>24h old contacts)
   - Real Lambda error aggregation
   - Real CloudWatch Logs Insights queries
   - Real S3 recording URL generation

2. **PDF Generation**
   - Playwright rendering quality
   - Page breaks on large flows
   - Node shapes and labels correct
   - Colors rendered as expected

3. **Browser Interactions**
   - Full-screen mode (F11)
   - Zoom in/out (Ctrl+/Ctrl-)
   - Copy-to-clipboard buttons
   - Download file verification (browser download dir)
   - Long-running operation progress bars

4. **Network Failures**
   - Simulate connection timeout (mock network failure)
   - Partial results on interrupted fetch
   - Retry behavior with exponential backoff
   - User cancel button during long-running operation

### Test Implementation Examples

#### Example 1: Profile Validation Test

```python
# tests/test_profiles.py
import json
from pathlib import Path
import pytest
from app import load_profiles, save_profile

def test_save_profile_creates_file(tmp_path):
    """Profile saved to JSON file with correct structure."""
    config_file = tmp_path / "ct_config.json"
    
    # Arrange: mock CONFIG_FILE path
    with patch('app.ctcfg.CONFIG_FILE', config_file):
        # Act
        save_profile("test-prod", "My Prod", "instance-123", "us-east-1", "/aws/connect/prod")
        
        # Assert
        assert config_file.exists()
        data = json.loads(config_file.read_text())
        assert data["gui_profiles"]["test-prod"]["display_name"] == "My Prod"
        assert data["gui_profiles"]["test-prod"]["instance_id"] == "instance-123"
        assert data["gui_profiles"]["test-prod"]["region"] == "us-east-1"

def test_profile_name_defaults_to_profile_key(tmp_path):
    """Empty display name defaults to profile key."""
    config_file = tmp_path / "ct_config.json"
    
    with patch('app.ctcfg.CONFIG_FILE', config_file):
        save_profile("test-dev", "", "instance-456", "us-west-2")
        
        data = json.loads(config_file.read_text())
        assert data["gui_profiles"]["test-dev"]["display_name"] == "test-dev"

def test_save_profile_preserves_added_at_timestamp(tmp_path):
    """Timestamp preserved when profile exists."""
    config_file = tmp_path / "ct_config.json"
    original_time = "2026-01-01T00:00:00+00:00"
    config_file.write_text(json.dumps({
        "gui_profiles": {
            "test-dev": {"added_at": original_time, "instance_id": "old"}
        }
    }))
    
    with patch('app.ctcfg.CONFIG_FILE', config_file):
        save_profile("test-dev", "Updated", "instance-789", "eu-west-1")
        
        data = json.loads(config_file.read_text())
        assert data["gui_profiles"]["test-dev"]["added_at"] == original_time
```

#### Example 2: Form Validation Test

```python
# tests/test_forms.py
import pytest
from datetime import datetime, timedelta

def test_date_range_validation():
    """Start date must be before end date."""
    from app import validate_date_range
    
    start = datetime(2026, 6, 30)
    end = datetime(2026, 6, 29)
    
    with pytest.raises(ValueError, match="start date must be before end date"):
        validate_date_range(start, end)

def test_uuid_validation():
    """Contact ID must be valid UUID format."""
    from app import validate_uuid
    
    assert validate_uuid("550e8400-e29b-41d4-a716-446655440000") is True
    assert validate_uuid("not-a-uuid") is False
    assert validate_uuid("") is False

def test_contact_search_form_validation():
    """Required date fields, optional filters."""
    from app import validate_contact_search_form
    
    # Valid form
    assert validate_contact_search_form(
        start="2026-06-30",
        end="2026-06-30",
        channel=None,
        queue=None
    ) == {"valid": True}
    
    # Missing date
    result = validate_contact_search_form(start=None, end="2026-06-30")
    assert result["valid"] is False
    assert "start date" in result["errors"]
```

#### Example 3: Export Format Test

```python
# tests/test_export.py
import csv
import json
from io import StringIO
import pytest

def test_csv_export_with_special_characters():
    """CSV export handles commas, quotes, newlines."""
    from app import export_contacts_to_csv
    
    contacts = [
        {
            "contact_id": "c1",
            "customer_endpoint": "+1-555-0100",
            "note": 'Issue: "Cannot login"'  # Contains quotes
        },
        {
            "contact_id": "c2",
            "customer_endpoint": "+1-555-0101",
            "note": "Multi-line\ncomment"  # Contains newline
        }
    ]
    
    csv_output = export_contacts_to_csv(contacts)
    
    # Parse and verify
    reader = csv.DictReader(StringIO(csv_output))
    rows = list(reader)
    assert rows[0]["note"] == 'Issue: "Cannot login"'
    assert rows[1]["note"] == "Multi-line\ncomment"

def test_json_export_datetime_serialization():
    """JSON export serializes datetime to ISO format."""
    from app import export_contacts_to_json
    from datetime import datetime
    
    contacts = [
        {
            "contact_id": "c1",
            "initiated_timestamp": datetime(2026, 6, 30, 10, 0, 0)
        }
    ]
    
    json_output = export_contacts_to_json(contacts)
    data = json.loads(json_output)
    
    assert data[0]["initiated_timestamp"] == "2026-06-30T10:00:00"
```

#### Example 4: API Mocking Test

```python
# tests/test_api_mocks.py
import pytest
from unittest.mock import patch, MagicMock
from app import page_contact_search

def test_contact_search_api_call_with_filters():
    """SearchContacts called with correct filters."""
    mock_client = MagicMock()
    mock_client.search_contacts.return_value = {
        "Contacts": [
            {
                "ContactId": "contact-001",
                "Channel": "VOICE",
                "InitiationMethod": "INBOUND",
                "QueueInfo": {"EnqueueTimestamp": 1234567890}
            }
        ]
    }
    
    with patch('boto3.client', return_value=mock_client):
        # Simulate form submission
        results = search_contacts(
            instance_id="instance-123",
            start_date="2026-06-30",
            end_date="2026-06-30",
            channel="VOICE"
        )
        
        # Assert API called with correct params
        mock_client.search_contacts.assert_called_once()
        call_args = mock_client.search_contacts.call_args
        assert call_args[1]["InstanceId"] == "instance-123"
        assert call_args[1]["SearchCriteria"]["Channel"]["Value"] == "VOICE"

def test_api_error_handling_unauthorized():
    """UnauthorizedOperation error shown to user."""
    mock_client = MagicMock()
    mock_client.search_contacts.side_effect = ClientError(
        {"Error": {"Code": "UnauthorizedOperation", "Message": "Not authorized"}},
        "SearchContacts"
    )
    
    with patch('boto3.client', return_value=mock_client):
        with pytest.raises(ClientError):
            search_contacts(instance_id="instance-123", start_date="2026-06-30", end_date="2026-06-30")
```

#### Example 5: Streamlit Widget Test

```python
# tests/test_ui_mock.py
from streamlit.testing.v1 import AppTest

def test_contact_search_page_submission():
    """Contact Search form submission loads results."""
    at = AppTest.from_file("app.py")
    
    # Simulate profile selection
    at.session_state.gui_profiles = {
        "test": {"instance_id": "i-123", "region": "us-east-1"}
    }
    at.session_state.active_profile = "test"
    
    # Run app
    at.run()
    
    # Navigate to Contact Search
    at.radio(key="nav").select("Contact Search")
    at.run()
    
    # Fill form
    at.text_input(key="start_date").set_value("2026-06-30")
    at.text_input(key="end_date").set_value("2026-06-30")
    
    # Click button (with mocked API)
    with patch('boto3.client') as mock_boto:
        mock_boto.return_value.search_contacts.return_value = {
            "Contacts": [{"ContactId": "c1", "Channel": "VOICE"}]
        }
        at.button(label="Search").click()
        at.run()
    
    # Assert result displayed
    assert "c1" in at.get("dataframe")[0].value.to_string()
```

### Test Execution Strategy

**Phase 1: Unit Tests (Week 1)**
- Run daily during development
- `pytest tests/test_profiles.py tests/test_credentials.py tests/test_forms.py`
- Target: 100% pass
- Time: ~30 seconds

**Phase 2: Integration Tests (Week 2)**
- Run after feature completion
- `pytest tests/test_api_mocks.py tests/test_export.py`
- Mock AWS, test data flows
- Time: ~2 minutes

**Phase 3: UI Tests (Week 3)**
- Run before release candidate
- `pytest tests/test_ui_mock.py tests/test_navigation.py`
- Streamlit widget interactions
- Time: ~5 minutes

**Phase 4: Manual Regression (Weekly)**
- Real AWS credentials, real instance
- All 11 pages, all major workflows
- Test data fixtures loaded
- Time: ~2 hours

### Test Framework & Dependencies

```
# requirements-dev.txt
pytest>=7.0.0
pytest-cov>=4.0.0
pytest-mock>=3.10.0
moto>=4.1.0  # AWS mocking library
streamlit>=1.25.0
streamlit-testing-util>=0.0.2
```

### CI/CD Integration

Example GitHub Actions workflow:

```yaml
# .github/workflows/test.yml
name: GUI Tests

on: [push, pull_request]

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      - run: pip install -r requirements-dev.txt
      - run: pytest tests/ -v --cov=connectToolsGui --cov-report=xml
      - uses: codecov/codecov-action@v3

  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - run: pip install flake8 black
      - run: black --check connectToolsGui/
      - run: flake8 connectToolsGui/ --max-line-length=120
```

### Coverage Goals

| Category | Target |
|----------|--------|
| Profile management | 95%+ |
| Form validation | 95%+ |
| Data parsing | 90%+ |
| Export formats | 90%+ |
| API error handling | 85%+ |
| Overall app code | 75%+ |



- **Contact Lens 24h Window:** Contacts >24h old may not have Lens data; test with recent contacts
- **SearchContacts Throttling:** 0.5 TPS limit means 2s between pages; large time ranges are slow
- **PDF Generation:** Playwright can be slow; set reasonable timeout (30s per flow)
- **Log Group Auto-discovery:** Works only if log group matches pattern `/aws/connect/<instance-alias>`; fallback to manual entry if needed
- **Stale Cache:** Flow Map cache not automatically refreshed; user must manually click "Refresh" if flows changed

