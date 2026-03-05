# Clara Answers - Quick Start Guide

## 🚀 Get Started in 3 Minutes

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Start the Dashboard

```bash
python app.py
```

You'll see:
```
Clara Answers Automation Dashboard
Access dashboard at: http://127.0.0.1:5000
```

### Step 3: Open Your Browser

Go to: **http://127.0.0.1:5000**

---

## 📝 Test the System

### Option 1: Use Sample Transcripts

We've included test transcripts in `test_transcripts/`:

1. **Upload Demo Call**
   - Click "Upload New Transcript"
   - Select "Demo Call (creates v1)"
   - Account ID: `ABC001`
   - Company Name: `ABC Fire Protection`
   - Upload: `test_transcripts/ABC_demo_call.txt`
   - Click "Process Transcript"

2. **Upload Onboarding Call**
   - Click "Upload New Transcript"  
   - Select "Onboarding Call (updates to v2)"
   - Account ID: `ABC001` (same as before)
   - Upload: `test_transcripts/ABC_onboarding_call.txt`
   - Click "Process Transcript"

3. **View Results**
   - Click on the ABC Fire Protection card
   - Explore all tabs (Overview, Memo, Agent Spec, Changes)
   - Download JSON files
   - View the HTML diff report

### Option 2: Create Your Own Transcript

Create a `.txt` file with a mock conversation including:
- Company name and location
- Business hours
- Services offered
- Emergency definitions
- Call handling preferences

---

## 🎯 What You'll See

### After Demo Call (v1)
- ✅ Account Memo JSON with extracted data
- ✅ Agent Spec with generated system prompt
- ⚠️ Questions/unknowns list (things missing from demo)

### After Onboarding Call (v2)
- ✅ Updated Account Memo
- ✅ Updated Agent Spec  
- ✅ Changelog showing what changed
- ✅ HTML diff report
- ✅ Resolved unknowns

---

## 📊 Understanding the Output

### Account Memo
Structured business data extracted from transcript:
- Business hours
- Services  
- Emergency definitions
- Routing rules

### Agent Spec
Retell-ready configuration including:
- **System Prompt**: Complete instructions for the AI agent
- **Key Variables**: Company-specific data
- **Transfer Protocol**: How to handle call routing
- **Fallback Protocol**: What to do when things fail

### Changes JSON
Field-by-field comparison showing:
- What changed from v1 to v2
- Previous vs new values
- Why it changed

---

## 💡 Tips

### Creating Good Test Transcripts

**Include in Demo Call:**
- Company name and general location
- Approximate business hours
- Types of services
- General idea of emergencies
- High-level pain points

**Include in Onboarding Call:**
- Exact business hours with timezone
- Precise address
- Specific emergency definitions
- Actual phone numbers for transfers
- Detailed routing logic
- Corner cases and special instructions

### Account ID Naming

Use clear, consistent IDs:
- ✅ `ABC001`, `FIRE123`, `HVAC_PHX_001`
- ❌ `a`, `test`, `12345`

---

## 🔧 Troubleshooting

**"Account not found" when uploading onboarding call**
→ Make sure you've uploaded a demo call with the same Account ID first

**"No file selected" error**
→ Ensure you've actually selected a file before clicking Process

**Missing data in extraction**
→ This is expected! Check the "Unknowns" section - these will be resolved in onboarding

**Nothing showing on dashboard**
→ You need to upload at least one demo call first

---

## 📁 Where Files Are Stored

```
outputs/accounts/<account_id>/
  v1/
    account_memo.json      ← Extracted data from demo
    agent_spec.json        ← Generated agent config
    transcript.txt         ← Original demo transcript
  v2/
    account_memo.json      ← Updated data from onboarding
    agent_spec.json        ← Updated agent config
    changes.json           ← Changelog
    changes_report.html    ← Visual diff report
    transcript.txt         ← Original onboarding transcript
```

---

## 🎬 Next Steps

1. **Try the sample transcripts** to understand the flow
2. **Create your own test transcripts** for different business types
3. **Explore the code** in `scripts/` to customize extraction
4. **Modify prompts** in `agent_generator.py` to match your needs
5. **Build out more features** (see README for ideas)

---

## 🆘 Need Help?

- Check the main **README.md** for full documentation
- Look at code comments in each script
- Review the sample transcripts for format examples
- Check Flask console output for error details

---

## ✨ What Makes This Cool

- ✅ **Zero Cost**: No APIs, no subscriptions, just Python
- ✅ **No Hallucination**: Explicitly tracks missing data
- ✅ **Version Control**: Complete v1→v2 tracking
- ✅ **Production-Ready Prompts**: Generates actual usable agent configs
- ✅ **Web Dashboard**: Easy to demo and evaluate
- ✅ **Idempotent**: Safe to re-run
- ✅ **Modular**: Each component is reusable

---

**You now have a complete onboarding automation system running locally!**

Experiment, customize, and scale as needed. 🚀
