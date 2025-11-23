# CloudMile Consultative Proposal Agent

A multi-agent AI system for generating technical proposals using **Gemini 2.5 Pro** and **DeepAgents** with embedded **Mermaid diagrams**.

## Features

- 🔍 **Automated Research**: Uses Google Grounded Search to research client requirements and Google Cloud solutions
- 📊 **Visual Diagrams**: Generates Mermaid flowcharts (architecture) and Gantt charts (timeline)
- 📝 **Professional Proposals**: Creates complete SOW documents with 7 comprehensive sections
- 🧩 **Fragment & Stitch**: Writes sections individually to handle long-form documents (5000+ words)
- 🚀 **Fast & Efficient**: Powered by Gemini 2.5 Pro for high-quality output
- 💾 **File Management**: Uses DeepAgents' FilesystemBackend for organized workspace

## Repository Structure

```text
Proposal_Agent/
├── src/
│   ├── main.py              # Main entry point (3-phase consultative loop)
│   ├── config.py            # Gemini & FilesystemBackend configuration
│   ├── prompts.py           # System prompts for agents
│   └── tools/
│       ├── search_tools.py  # Google Grounded Search
│       └── file_tools.py    # append_to_report and utilities
├── tests/
│   ├── __init__.py
│   └── test_backend.py      # FilesystemBackend test utility
├── workspace/               # Output directory (auto-created)
├── .env                     # API keys (create this)
├── requirements.txt         # Dependencies
├── spec.md                  # Project specification
├── PROMPT_STRUCTURE.md      # Documentation on 7-section structure
└── proposal_config.json     # Example configuration
```

## Setup

### 1. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API Key

Create a `.env` file in the project root:

```bash
GOOGLE_API_KEY=your_google_api_key_here
```

Get your API key from: https://aistudio.google.com/apikey

## Usage

### Run the Agent

```bash
source venv/bin/activate  # Activate virtual environment
python -m src.main
```

### Example Request

```
>> Client Request: Create a PoC proposal for migrating legacy data warehouse to BigQuery with ML capabilities
```

The agent will execute a **3-phase consultative loop**:

#### **Phase 1: Research**
- Performs 2-3 grounded web searches
- Researches client's business strategy, technical landscape, and pain points
- Saves findings to `workspace/research_context.md`

#### **Phase 2: Planning**
- Reads research context
- Creates a todo list with 7 sections
- Generates `workspace/proposal_config.json` with section definitions

#### **Phase 3: Execution (Fragment & Stitch)**
- Writes each section individually (01-07)
- Stitches sections into `workspace/Final_Proposal.md`
- Includes Mermaid diagrams in Architecture and Scope of Work sections

## Output Structure

Generated proposals contain **7 comprehensive sections**:

1. **Executive Summary** - Strategic overview and value proposition
2. **Business Requirements** - Client pain points and technical challenges
3. **Architecture** - Solution design with **Mermaid flowchart** (data flow diagram)
4. **Scope of Work** - WBS table, **Mermaid Gantt chart**, and RACI matrix (~20 man-days)
5. **Assumptions & Out of Scope** - Clear boundaries and prerequisites
6. **Success Criteria** - Measurable goals (performance, freshness, etc.)
7. **Commercials** - Professional services costs and GCP consumption estimates

### Example Output Files

```
workspace/
├── research_context.md       # Research findings
├── proposal_config.json      # Section plan
├── 01_executive_summary.md   # Individual sections
├── 02_business_requirements.md
├── 03_architecture.md        # Contains Mermaid flowchart
├── 04_scope_of_work.md       # Contains Gantt chart + WBS + RACI
├── 05_assumptions.md
├── 06_success_criteria.md
├── 07_commercials.md
└── Final_Proposal.md         # Complete stitched proposal
```

## Architecture

### How It Works

The agent uses a **3-phase consultative loop**:

1. **Research Phase**: `research_agent` gathers context via Google Grounded Search
2. **Planning Phase**: Orchestrator creates a dynamic 7-section plan
3. **Execution Phase**: `writer_agent` writes sections one-by-one, orchestrator stitches them

### Key Components

- **Gemini 2.5 Pro**: Advanced LLM for high-quality technical writing
- **DeepAgents**: Multi-agent framework with built-in file tools
- **FilesystemBackend**: Sandboxed workspace for file operations
- **Google Grounded Search**: Web search with citations
- **Fragment & Stitch Pattern**: Prevents context window overflow

### Agent Roles

| Agent | Role | Tools |
|-------|------|-------|
| **Orchestrator** | Manages workflow, planning, stitching | `append_to_report`, `write_todos`, `ls`, `read_file` |
| **Researcher** | Web research and context gathering | `google_grounded_search` |
| **Writer** | Writes individual sections with Mermaid diagrams | `write_file` |

## Troubleshooting

### "No module named 'src'"
Run with `-m` flag: `python -m src.main` (not `python src/main.py`)

### "ModuleNotFoundError: No module named 'deepagents'"
Activate venv: `source venv/bin/activate` and install: `pip install -r requirements.txt`

### "504 Deadline Exceeded"
The Google API is timing out. Try:
- Shorter, more focused requests
- Check your internet connection
- Verify your API key is valid

### No files in workspace
The agent may have encountered an error. Check:
- The terminal output for error messages
- Run `ls -la workspace/` to verify files were created
- Check that your API key is set correctly in `.env`

### Missing Mermaid diagrams
Verify the final proposal contains:
- Architecture section (03) with ````mermaid graph LR` flowchart
- Scope of Work section (04) with ````mermaid gantt` chart

## Development

### Test FilesystemBackend

```bash
python -m tests.test_backend
```

This utility script verifies that the FilesystemBackend is configured correctly and can perform basic read/write operations.

## Technical Specifications

- **LLM Model**: `gemini-2.5-pro` (via `langchain-google-genai`)
- **Framework**: `deepagents` with LangGraph orchestration
- **Python**: 3.8+
- **Output Format**: Markdown with Mermaid diagram syntax

## License

MIT
