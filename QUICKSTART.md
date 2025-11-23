# Quick Start Guide

## How to Run the Proposal Agent

### 1. Activate Virtual Environment
```bash
source venv/bin/activate
# or if 'source' doesn't work:
./venv/bin/activate
```

### 2. Run the Agent
```bash
python -m src.main
# or if 'python' is not found:
./venv/bin/python -m src.main
```

### 3. Enter Your Request
When prompted, enter a client request like:
```
>> Client Request: Create a PoC proposal for migrating legacy data warehouse to BigQuery with ML capabilities
```

### 4. Watch the Agent Work
The agent will execute in 3 phases:
- 🔍 **RESEARCH PHASE**: Searches for client info and GCP solutions
- 🎯 **ORCHESTRATOR**: Plans the 7-section structure
- ✍️  **WRITING PHASE**: Writes each section and stitches them together

### 5. Check the Output
After completion, check the `workspace/` folder:
```bash
ls -la workspace/
```

You should see:
- `research_context.md` - Research findings
- `proposal_config.json` - Section plan
- `01_executive_summary.md` through `07_commercials.md` - Individual sections
- `Final_Proposal.md` - Complete stitched proposal with Mermaid diagrams

## Example Commands

### Test the Backend
```bash
./venv/bin/python -m tests.test_backend
```

### View Generated Files
```bash
cat workspace/Final_Proposal.md
```

### Clear Workspace (Start Fresh)
```bash
rm -rf workspace/*
```

## Troubleshooting

### "command not found: python"
Use the full path to Python in your venv:
```bash
./venv/bin/python -m src.main
```

### "No module named 'src'"
Make sure you're running from the project root directory:
```bash
cd /Users/cmtest/Desktop/Proposal_Agent
./venv/bin/python -m src.main
```

### "GOOGLE_API_KEY not found"
Make sure your `.env` file exists with:
```
GOOGLE_API_KEY=your_api_key_here
```
