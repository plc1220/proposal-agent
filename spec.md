# Project Specification: CloudMile Consultative Proposal Agent

## 1. Overview
The **CloudMile Consultative Proposal Agent** is an autonomous AI system designed to generate high-quality, technically accurate Statements of Work (SOWs). Unlike template-fillers, this agent acts as a **Solution Architect**: it researches the client, plans a customized solution, and generates the proposal iteratively using a **Fragment & Stitch** mechanism with embedded Mermaid diagrams.

## 2. Technical Architecture

### 2.1 Core Stack
* **Framework:** `deepagents` (Python)
* **Orchestration:** LangGraph (via DeepAgents middleware)
* **LLM:** Google Gemini 2.5 Pro (`gemini-2.5-pro`)
* **Search:** Google Grounded Search (via `google_grounded_search` tool)
* **Storage:** FilesystemBackend (`./workspace`)

### 2.2 The Consultative Loop (3-Phase)
The agent operates in three distinct phases:

1.  **Phase 1: Research (The Analyst)**
    * **Trigger:** User Request (e.g., "Create a PoC proposal for migrating to BigQuery").
    * **Action:** The `research_agent` performs grounded web searches to identify:
        * Client's business strategy and digital transformation goals
        * Industry compliance requirements
        * Technical landscape and pain points
    * **Output:** `/research_context.md` (saved to workspace)

2.  **Phase 2: Planning (The Architect)**
    * **Trigger:** Completion of Research phase
    * **Action:** The Orchestrator:
        1. Reads `/research_context.md`
        2. Creates a todo list with 7 sections using `write_todos`
        3. Generates `/proposal_config.json` with section definitions
    * **Logic:** The plan is *not* static; it injects specific client findings from research into each section's task instructions
    * **Output:** `/proposal_config.json` (7-section structure)

3.  **Phase 3: Execution (Fragment & Stitch)**
    * **Trigger:** Valid proposal_config.json exists
    * **Action:** The Orchestrator loops through ALL 7 sections **one at a time**:
        1. Delegates to `writer_agent` with specific task_instruction
        2. Writer saves section to file (e.g., `/01_executive_summary.md`)
        3. Orchestrator calls `append_to_report` to stitch section into `/Final_Proposal.md`
        4. Updates todo list to mark section complete
    * **Constraint:** Sections are written sequentially to avoid context window overflow
    * **Output:** `/Final_Proposal.md` (complete stitched proposal)

## 3. Agent Roles & Responsibilities

| Agent Role | System Name | Responsibilities | Tools |
| :--- | :--- | :--- | :--- |
| **Orchestrator** | `agent` (Root) | Manages 3-phase workflow, Planning, Stitching files | `append_to_report`, `write_todos`, `ls`, `read_file` |
| **Researcher** | `research_agent` | Web research, Context gathering | `google_grounded_search` |
| **Writer** | `writer_agent` | Writes individual proposal sections with Mermaid diagrams | `write_file` (Native) |

## 4. Proposal Structure (7 Sections)

The agent generates proposals with the following structure:

1. **Executive Summary** - High-level overview and value proposition
2. **Business Requirements** - Client pain points and technical challenges
3. **Architecture** - Proposed solution with **Mermaid flowchart** (graph LR)
4. **Scope of Work** - WBS table, **Mermaid Gantt chart**, and RACI matrix (~20 man-days)
5. **Assumptions & Out of Scope** - Clear boundaries and prerequisites
6. **Success Criteria** - Measurable goals (performance, freshness, etc.)
7. **Commercials** - Professional services costs and GCP consumption estimates

### 4.1 Proposal Config (JSON)
Generated dynamically in Phase 2:
```json
{
  "project_name": "[Client] Data Modernization PoC",
  "customer_context": "Summary from research - business pains and goals",
  "sections": [
    {
      "id": "1",
      "filename": "/01_executive_summary.md",
      "task_instruction": "Write Executive Summary highlighting [specific client goal from research]..."
    }
    // ... 6 more sections
  ]
}
```

## 5. Key Features

### 5.1 Mermaid Diagram Integration
- **Architecture Section (3):** Includes Mermaid flowchart showing data flow from on-prem to GCP
- **Scope of Work Section (4):** Includes Mermaid Gantt chart with project timeline and milestones

### 5.2 Fragment & Stitch Pattern
- Prevents context window overflow by writing sections individually
- Each section is immediately stitched into the final document
- Enables generation of long-form proposals (5000+ words)

## 6. Success Criteria

1.  **Contextual Accuracy:** Proposal references real client strategies found during research
2.  **Technical Depth:** Correct Google Cloud terminology (BigQuery, Dataflow, BQML, Looker, etc.)
3.  **Visual Elements:** Contains Mermaid diagrams (architecture flowchart + Gantt chart)
4.  **Completeness:** Final output is a single, cohesive Markdown file with all 7 sections
5.  **Structure:** Includes WBS table, RACI matrix, and detailed cost breakdown
