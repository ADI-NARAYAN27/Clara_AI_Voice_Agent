# Clara Answers - AI Voice Agent Automation Pipeline

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/flask-3.0.0-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## 🎯 Overview

A zero-cost automation pipeline that converts client conversation transcripts into structured AI voice agent configurations for Clara Answers.

This system simulates the complete onboarding workflow for Clara, an AI voice agent built on Retell that handles inbound calls for service businesses (fire protection, HVAC, electrical, sprinkler contractors, etc.).

## 🏗️ Architecture

### Core Components

1. **Extraction Layer** (`scripts/extractor.py`)
   - Parses call transcripts
   - Extracts structured business information
   - Does NOT hallucinate missing values
   - Stores unknowns explicitly

2. **Agent Generator** (`scripts/agent_generator.py`)
   - Converts account memos into agent specs
   - Generates comprehensive system prompts
   - Creates Retell-ready configurations

3. **Patcher** (`scripts/patcher.py`)
   - Updates v1 configs to v2 safely
   - Preserves unchanged fields
   - Merges new data intelligently

4. **Diff Generator** (`scripts/diff_generator.py`)
   - Creates detailed changelogs
   - Tracks version differences
   - Generates HTML reports

5. **Pipeline Orchestrator** (`pipeline.py`)
   - Coordinates all components
   - Manages version control
   - Ensures idempotency

6. **Web Dashboard** (`app.py`)
   - Upload transcripts
   - View configurations
   - Compare versions
   - Download outputs

## 📁 Project Structure

```
Clara/
├── scripts/
│   ├── extractor.py          # Transcript → Account Memo
│   ├── agent_generator.py    # Memo → Agent Spec
│   ├── patcher.py            # v1 → v2 Updates
│   └── diff_generator.py     # Changelog Generator
├── templates/
│   ├── index.html            # Dashboard
│   ├── upload.html           # Upload Interface
│   └── account_detail.html   # Account Details
├── static/                   # Static assets
├── uploads/                  # Uploaded transcripts
├── outputs/
│   └── accounts/
│       └── <account_id>/
│           ├── v1/
│           │   ├── account_memo.json
│           │   ├── agent_spec.json
│           │   └── transcript.txt
│           └── v2/
│               ├── account_memo.json
│               ├── agent_spec.json
│               ├── changes.json
│               ├── agent_spec_diff.json
│               ├── changes_report.html
│               └── transcript.txt
├── app.py                    # Flask Web App
├── pipeline.py               # Main Orchestrator
└── requirements.txt
```

## 📊 Data Schemas

### Account Memo JSON

```json
{
  "account_id": "string",
  "company_name": "string",
  "business_hours": {
    "days": ["Monday", "Tuesday", ...],
    "start": "8am",
    "end": "5pm",
    "timezone": "EST"
  },
  "office_address": "string",
  "services_supported": ["fire protection", "sprinkler", ...],
  "emergency_definition": ["fire", "water leak", ...],
  "emergency_routing_rules": {},
  "non_emergency_routing_rules": {},
  "call_transfer_rules": {},
  "integration_constraints": [],
  "after_hours_flow_summary": "string",
  "office_hours_flow_summary": "string",
  "questions_or_unknowns": [],
  "notes": "string",
  "transcript_type": "demo" | "onboarding",
  "extracted_at": "ISO timestamp"
}
```

### Agent Spec JSON

```json
{
  "agent_name": "string",
  "voice_style": "string",
  "system_prompt": "string (comprehensive prompt)",
  "key_variables": {},
  "call_transfer_protocol": {},
  "fallback_protocol": {},
  "version": "v1" | "v2",
  "account_id": "string",
  "generated_at": "ISO timestamp"
}
```

### Changes JSON

```json
{
  "account_id": "string",
  "from_version": "v1",
  "to_version": "v2",
  "changed_fields": ["field1", "field2", ...],
  "changes": {
    "field_name": {
      "previous_value": {},
      "new_value": {},
      "change_type": "added|modified|expanded",
      "reason": "string"
    }
  },
  "summary": "string"
}
```

## 🚀 Getting Started

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Run the web dashboard
python app.py
```

### Access Dashboard

Open browser to: `http://127.0.0.1:5000`

## 🔄 Workflow

### Step 1: Demo Call (Create v1)

1. Upload demo call transcript
2. Provide Account ID and Company Name
3. System extracts available information
4. Generates v1 configuration
5. Marks unknowns/questions

### Step 2: Onboarding Call (Update to v2)

1. Upload onboarding call transcript
2. Provide Account ID (must exist)
3. System extracts complete information
4. Patches v1 with new data
5. Generates changelog
6. Creates v2 configuration

### Version Control Rules

- **v1**: Generated from demo call (exploratory, may have gaps)
- **v2**: Updated from onboarding call (complete, operational)
- **Idempotent**: Re-running same input produces same output
- **Safe Updates**: Only changed fields are updated
- **No Hallucination**: Missing data is marked as unknown

## 🎨 Web Dashboard Features

### Main Dashboard
- List all accounts
- View version status
- Quick stats (total accounts, v1-only, v2-complete)
- Navigate to account details

### Upload Page
- Upload demo or onboarding transcripts
- Drag-and-drop support
- Real-time processing status
- Auto-redirect to results

### Account Detail Page
- **Overview Tab**: Status, unknowns, downloads
- **Memo Tab**: Side-by-side v1/v2 comparison
- **Agent Spec Tab**: System prompts & full configs
- **Changes Tab**: Detailed diff with explanations

## 🛡️ Engineering Principles

### 1. No Hallucination
- Never invent missing data
- Explicitly track unknowns
- Require onboarding call to resolve gaps

### 2. Clean Separation
- Each script has single responsibility
- Modular, reusable code
- Clear interfaces

### 3. Explicit Unknown Handling
```python
if not hours["timezone"]:
    self.questions_or_unknowns.append("Timezone not specified")
```

### 4. Version Control
- Clear v1/v2 separation
- Complete changelog tracking
- Preserve history

### 5. Idempotency
- Running twice = same result
- Safe to re-process
- No duplicate data

## 🔧 Usage Examples

### Programmatic Usage

```python
from pipeline import ClaraPipeline

# Initialize
pipeline = ClaraPipeline()

# Process demo call
result = pipeline.process_demo_transcript(
    transcript_path="demo_call.txt",
    account_id="ABC001",
    company_name="ABC Fire Protection"
)

# Process onboarding call
result = pipeline.process_onboarding_transcript(
    transcript_path="onboarding_call.txt",
    account_id="ABC001"
)

# Get account info
info = pipeline.get_account_info("ABC001")

# List all accounts
accounts = pipeline.list_all_accounts()
```

### Direct Script Usage

```python
from scripts.extractor import TranscriptExtractor
from scripts.agent_generator import AgentGenerator

# Extract memo
extractor = TranscriptExtractor()
memo = extractor.extract_account_memo(
    transcript="...",
    account_id="ABC001",
    company_name="ABC Fire Protection",
    transcript_type="demo"
)

# Generate agent spec
generator = AgentGenerator()
spec = generator.generate_agent_spec(memo, version="v1")
```

## 📝 System Prompt Generation

The system generates comprehensive prompts including:

### Business Hours Flow
1. Professional greeting
2. Purpose identification
3. Information collection (name, phone)
4. Call routing/transfer
5. Transfer failure handling
6. "Anything else?" check
7. Professional closing

### After-Hours Flow
1. After-hours greeting
2. Emergency check
3. **If Emergency**: Immediate info collection + transfer
4. **If Non-Emergency**: Message taking + callback promise
5. Transfer failure protocol
6. Professional closing

### Critical Rules
- Never mention technical details to caller
- Keep questions concise
- Always confirm information
- Empathetic for emergencies
- Assure follow-up on failures

## 🔍 Key Features

### Smart Extraction
- Regex patterns for business hours
- Service keyword detection
- Emergency definition parsing
- Phone number extraction
- Address pattern matching

### Intelligent Patching
- Only updates meaningful changes
- Preserves v1 data when v2 is empty
- Merges lists intelligently
- Tracks completeness scores

### Detailed Diffs
- Field-level change tracking
- Change type classification (added, modified, expanded)
- Human-readable summaries
- HTML report generation

### Web UI
- Clean, modern interface
- Real-time processing
- Download all artifacts
- Side-by-side comparison

## 📈 Scalability

This is architected as a mini **internal product**, not a one-off script:

- **Batch Processing**: Can process multiple accounts
- **Logging**: Full operation logs
- **Error Handling**: Graceful failures
- **Extensible**: Easy to add new extractors
- **Testable**: Modular components

## 🧪 Testing

Create test transcripts in a `test_transcripts/` directory:

### Demo Call Example
```
We're ABC Fire Protection, located at 123 Main Street, Chicago.
We handle fire protection and sprinkler systems.
We're open Monday through Friday, 8am to 5pm Central Time.

For emergencies, we need calls transferred immediately.
For regular service requests, collect their info and we'll call back.
```

### Onboarding Call Example
```
This is the onboarding call for ABC Fire Protection.

Our exact business hours are Monday through Friday, 8:00 AM to 5:00 PM Central Time.
Our office is at 123 Main Street, Suite 200, Chicago, IL 60601.

We provide fire protection, sprinkler installation and maintenance, and fire alarm services.

Emergencies are defined as: active fires, water leaks from sprinkler systems, or fire alarm malfunctions.

For emergencies, transfer immediately to 555-123-4567 (on-call technician).
If transfer fails, take name, phone, and address and assure 15-minute callback.

For non-emergencies during business hours, transfer to main office at 555-123-4500.
After hours, take message and confirm next-business-day callback.
```

## 🚨 Error Handling

The system handles:
- Missing v1 when processing onboarding call
- Invalid file uploads
- Malformed transcripts
- Missing required fields
- Duplicate processing (idempotent)

## 📦 Deliverables

For each account, the system produces:

### V1 Output
- `account_memo.json` - Extracted business data
- `agent_spec.json` - Agent configuration
- `transcript.txt` - Original transcript

### V2 Output
- `account_memo.json` - Updated business data
- `agent_spec.json` - Updated agent config
- `changes.json` - Structured diff
- `agent_spec_diff.json` - Agent spec changes
- `changes_report.html` - Visual diff report
- `transcript.txt` - Original onboarding transcript

## 🎯 Business Value

This automation pipeline:

1. **Eliminates Manual Work**: No more manual config writing
2. **Ensures Consistency**: Same format for all clients
3. **Tracks Changes**: Complete audit trail
4. **Catches Gaps**: Explicit unknown tracking
5. **Accelerates Onboarding**: Minutes instead of hours
6. **Reduces Errors**: Automated extraction and validation

## 🔐 Security Notes

- Runs locally (zero external dependencies)
- No API calls or data transmission
- File uploads stored locally
- No authentication required (internal tool)

## 📞 Support

For questions or issues, refer to:
- Code documentation in each module
- HTML comments in templates
- Logging output in console

## 🔮 Future Enhancements

Potential improvements:
- LLM integration for better extraction
- n8n workflow export
- Email notifications
- Bulk import/export
- Advanced search/filtering
- Version rollback capability
- Integration with Retell API
- Automated testing suite

---

**Built with Python, Flask, and attention to detail.**

**Zero external costs. Maximum operational value.**
