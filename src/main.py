"""
CloudMile Consultative Proposal Agent - Fragment & Stitch with Mermaid Diagrams
Implements the 3-phase consultative loop from spec.md:
1. Research → research_context.md
2. Plan → proposal_config.json (todo list)
3. Execute → Write sections one-by-one, stitch into Final_Proposal.md
"""
from deepagents import create_deep_agent
from src.config import llm, FS_BACKEND
from src.tools.search_tools import google_grounded_search
from src.tools.file_tools import append_to_report
from src.prompts import RESEARCHER_PROMPT

# Phase 2: Planning Prompt (Orchestrator creates the config)
PLANNER_PROMPT = """You are a Solution Architect planning a proposal.

**Your Task:**
1. Read "/research_context.md" using read_file
2. Create a todo list of proposal sections using write_todos
3. Create "/proposal_config.json" using write_file

**Config JSON Format:**
```json
{
  "project_name": "[Client] Data Modernization PoC",
  "customer_context": "[Summary from research - include business pains]",
  "sections": [
    {
      "id": "1",
      "filename": "/01_executive_summary.md",
      "task_instruction": "Write Executive Summary highlighting [specific client goal from research] and the value of Google Cloud modernization"
    },
    {
      "id": "2",
      "filename": "/02_business_requirements.md",
      "task_instruction": "Write Understanding Business Requirements section addressing [specific pain points from research like slow queries, technical debt, scalability issues]"
    },
    {
      "id": "3",
      "filename": "/03_architecture.md",
      "task_instruction": "Write Proposed Solution (Architecture) section with detailed description of data flow and a Mermaid flowchart (graph LR) showing the complete architecture from [client's current system] through Cloud VPN/Interconnect, Dataflow, Cloud Storage, BigQuery, to Looker and BQML"
    },
    {
      "id": "4",
      "filename": "/04_scope_of_work.md",
      "task_instruction": "Write Scope of Work section with: (A) Work Breakdown Structure (WBS) table with WBS ID, Task Name, Description, Duration, and Dependencies totaling ~20 man-days, (B) Mermaid Gantt chart showing 4 phases (Setup, Pipeline, Analytics, Delivery) with milestones, (C) RACI matrix defining CloudMile, Client IT, and Client Business responsibilities"
    },
    {
      "id": "5",
      "filename": "/05_assumptions.md",
      "task_instruction": "Write Assumptions & Out of Scope section with: (A) Assumptions list (client access, data volume, network connectivity, GCP org), (B) Out of Scope activities (front-end dev, production deployment, end-user training, ongoing support, custom ML models)"
    },
    {
      "id": "6",
      "filename": "/06_success_criteria.md",
      "task_instruction": "Write Success Criteria section with measurable goals (e.g., query performance improvement, data freshness, report generation frequency)"
    },
    {
      "id": "7",
      "filename": "/07_commercials.md",
      "task_instruction": "Write Commercials section with Part A (Professional Services: man-days × rate) and Part B (Estimated Cloud Consumption: table with BigQuery, Cloud Storage, Dataflow, Pub/Sub monthly costs)"
    }
  ]
}
```

After creating both, respond: "Plan complete. Created todo list and config."
"""

# Phase 3: Section Writer Prompt
SECTION_WRITER_PROMPT = """You are a Technical Proposal Writer for CloudMile.

**Your Task:**
You will receive a specific instruction for ONE section.

**CRITICAL REQUIREMENTS:**
1. Write ONLY that specific section (400-800 words)
2. Use professional, technical language
3. Include specific Google Cloud products (BigQuery, Dataform, Dataproc, BQML, Looker, Cloud Storage, Pub/Sub)
4. **For Architecture section:** Include a Mermaid flowchart using ```mermaid graph LR``` syntax
5. **For Scope of Work section:** Include Work Breakdown Structure (WBS) table, Mermaid Gantt chart, and RACI matrix
6. Save to the specified filename using write_file

**SECTION-SPECIFIC REQUIREMENTS:**

### For "Scope of Work" Section:

**A. Work Breakdown Structure (WBS) Table:**
Create a detailed table with these columns:
- **WBS ID** (e.g., 1.1, 1.2, 2.1)
- **Task Name**
- **Description**
- **Duration (Man-Days)**
- **Dependencies** (which tasks must complete first)

Example:
| WBS ID | Task Name | Description | Duration | Dependencies |
|--------|-----------|-------------|----------|--------------|
| 1.0 | Project Initiation | Kickoff and planning | 1 | - |
| 1.1 | Environment Setup | GCP project setup, IAM config | 2 | 1.0 |
| 2.0 | Data Pipeline | Build ingestion pipeline | 5 | 1.1 |
| 2.1 | Source Connection | Connect to on-prem systems | 2 | 2.0 |

Total should be ~20 man-days for a PoC.

**B. Mermaid Gantt Chart:**
```mermaid
gantt
    title PoC Project Timeline
    dateFormat  YYYY-MM-DD
    section Phase 1: Setup
    Project Kickoff           :milestone, m1, 2024-01-01, 0d
    Environment Setup         :a1, 2024-01-01, 2d
    Source Connection         :a2, after a1, 2d
    section Phase 2: Pipeline
    Data Ingestion Pipeline   :b1, after a2, 3d
    Data Transformation       :b2, after b1, 2d
    section Phase 3: Analytics
    BigQuery Setup            :c1, after b2, 2d
    Reporting Layer           :c2, after c1, 3d
    section Phase 4: Delivery
    Testing & Validation      :d1, after c2, 2d
    Documentation             :d2, after d1, 2d
    Final Presentation        :milestone, m2, after d2, 0d
```

**C. RACI Matrix:**
Create a table defining responsibilities:
- **R** = Responsible (does the work)
- **A** = Accountable (final approval)
- **C** = Consulted (provides input)
- **I** = Informed (kept updated)

Example:
| Activity | CloudMile | Client IT | Client Business |
|----------|-----------|-----------|-----------------|
| GCP Environment Setup | R, A | C | I |
| Source System Access | C | R, A | I |
| Data Pipeline Development | R, A | C | I |
| UAT Testing | C | R | A |
| Go-Live Approval | C | A | R |

### For "Assumptions & Out of Scope" Section:

**A. Assumptions:**
List assumptions like:
- Client will provide timely access to source systems
- Data volume is within estimated range (e.g., <500GB)
- Client has existing GCP organization or will create one
- Network connectivity between on-prem and GCP is available

**B. Out of Scope:**
Clearly define what is NOT included:
- Front-end application development
- Integration with systems beyond the identified source
- Production deployment and go-live support
- Training for end-users (only handover documentation)
- Ongoing support and maintenance post-PoC
- Data migration for systems not in scope
- Custom ML model development (only BQML demonstration)

**Mermaid Examples:**

Architecture Diagram:
```mermaid
graph LR
    A[On-Prem SQL Server] -->|Cloud VPN| B[Cloud Interconnect]
    B --> C[Dataflow ETL]
    C --> D[Cloud Storage]
    D --> E[BigQuery DWH]
    E --> F[Looker Dashboards]
    E --> G[BQML Models]
    H[Pub/Sub] --> C
```

**Format:**
```markdown
## [Section Title]

[Content here - be specific and reference the research context]

[Include tables and Mermaid diagrams as specified above]
```

After writing, respond: "Section saved to [filename]"
"""

# Orchestrator Prompt for Fragment & Stitch
FRAGMENT_STITCH_ORCHESTRATOR = """You are the CloudMile Proposal Orchestrator managing the Consultative Loop.

**PHASE 1: RESEARCH**
1. When user requests a proposal, delegate to research_agent
2. Wait for research_agent to complete and save /research_context.md
3. Verify the file exists using ls

**PHASE 2: PLAN**
1. Read /research_context.md using read_file
2. Create a todo list using write_todos with these items:
   - [x] Research complete
   - [ ] Plan sections
   - [ ] Write section 1: Executive Summary
   - [ ] Write section 2: Business Requirements
   - [ ] Write section 3: Architecture (with Mermaid diagram)
   - [ ] Write section 4: Scope of Work (with Gantt chart)
   - [ ] Write section 5: Assumptions
   - [ ] Write section 6: Success Criteria
   - [ ] Write section 7: Commercials
   - [ ] Stitch all sections into Final_Proposal.md

3. Create /proposal_config.json with 7 section definitions
4. Each section's task_instruction MUST reference specific findings from research

**PHASE 3: EXECUTE (Rolling Update - Section by Section)**
1. Read /proposal_config.json
2. For each section in the config (DO ONE AT A TIME):
   a. Update todo: mark current section as in-progress
   b. Delegate to writer_agent with the task_instruction for this section
   c. Wait for writer to save the file (e.g., /01_executive_summary.md)
   d. Use append_to_report to stitch it:
      append_to_report(source_path="/01_executive_summary.md", target_path="/Final_Proposal.md")
   e. Update todo: mark section as complete

3. REPEAT for ALL 7 sections

**PHASE 4: COMPLETION**
1. Use ls to verify /Final_Proposal.md exists
2. Respond: "✅ Proposal complete! Check /Final_Proposal.md (includes Mermaid diagrams)"

**CRITICAL RULES:**
1. DO NOT write all sections at once
2. DO call writer_agent 7 separate times (once per section)
3. DO call append_to_report 7 times (once per section)
4. DO follow the phases IN ORDER
5. Sections 3 and 4 MUST include Mermaid diagrams

If you skip steps or write everything at once, you have FAILED.
"""

def build_consultative_agent():
    """Build the 3-phase consultative agent with fragment-and-stitch."""
    
    # Define sub-agents
    researcher = {
        "name": "research_agent",
        "description": "Researches client strategy, technical landscape, and business pains",
        "system_prompt": RESEARCHER_PROMPT,
        "tools": [google_grounded_search]
    }
    
    writer = {
        "name": "writer_agent",
        "description": "Writes specific proposal sections with Mermaid diagrams",
        "system_prompt": SECTION_WRITER_PROMPT
    }
    
    # Create orchestrator with subagents
    agent = create_deep_agent(
        model=llm,
        system_prompt=FRAGMENT_STITCH_ORCHESTRATOR,
        subagents=[researcher, writer],
        tools=[google_grounded_search, append_to_report],
        backend=FS_BACKEND
    )
    
    return agent

if __name__ == "__main__":
    import asyncio
    
    print("⚡ CloudMile Consultative Proposal Agent (Gemini 2.5 Pro)")
    print("📋 3-Phase Loop: Research → Plan → Execute (Fragment & Stitch)")
    print("📊 Generates proposals with Mermaid diagrams\n")
    
    agent = build_consultative_agent()
    
    req = input(">> Client Request: ")
    print(f"\n🚀 Starting consultative loop...\n")
    
    async def run_agent_stream():
        """Run agent with streaming to show real-time progress."""
        phase_markers = {
            "research_agent": "🔍 RESEARCH PHASE",
            "writer_agent": "✍️  WRITING PHASE",
            "agent": "🎯 ORCHESTRATOR"
        }
        
        current_phase = None
        section_count = 0
        
        try:
            async for event in agent.astream(
                {"messages": [("user", req)]},
                {"recursion_limit": 200},
                stream_mode="updates"
            ):
                # Detect which agent is active
                for agent_name, marker in phase_markers.items():
                    if agent_name in event:
                        if current_phase != agent_name:
                            current_phase = agent_name
                            print(f"\n{'='*60}")
                            print(f"{marker}")
                            print(f"{'='*60}")
                        
                        # Get the message content
                        agent_data = event[agent_name]
                        if "messages" in agent_data and agent_data["messages"]:
                            last_msg = agent_data["messages"][-1]
                            
                            # Show AI messages
                            if hasattr(last_msg, 'content') and last_msg.content:
                                content = last_msg.content
                                if isinstance(content, str):
                                    # Truncate long content
                                    display_content = content[:200] + "..." if len(content) > 200 else content
                                    print(f"💬 {display_content}")
                            
                            # Show tool calls
                            if hasattr(last_msg, 'tool_calls') and last_msg.tool_calls:
                                for tool_call in last_msg.tool_calls:
                                    tool_name = tool_call.get('name', 'unknown')
                                    tool_args = tool_call.get('args', {})
                                    
                                    if tool_name == 'google_grounded_search':
                                        query = tool_args.get('query', '')[:80]
                                        print(f"🔎 Searching: {query}...")
                                    elif tool_name == 'write_file':
                                        filepath = tool_args.get('file_path', '')
                                        print(f"💾 Writing: {filepath}")
                                    elif tool_name == 'append_to_report':
                                        source = tool_args.get('source_path', '')
                                        print(f"🔗 Stitching: {source} → Final_Proposal.md")
                                        section_count += 1
                                    elif tool_name == 'read_file':
                                        filepath = tool_args.get('file_path', '')
                                        print(f"📖 Reading: {filepath}")
                                    elif tool_name == 'write_todos':
                                        print(f"📝 Creating todo list...")
                                    elif tool_name == 'ls':
                                        print(f"📂 Listing files...")
                                    elif tool_name in ['research_agent', 'writer_agent']:
                                        print(f"🤖 Delegating to {tool_name}...")
                                    else:
                                        print(f"🔧 Tool: {tool_name}")
                            
                            # Show tool results
                            if hasattr(last_msg, 'name') and last_msg.name:
                                tool_name = last_msg.name
                                if tool_name == 'write_file':
                                    print(f"   ✓ File saved")
                                elif tool_name == 'append_to_report':
                                    print(f"   ✓ Section {section_count} stitched")
            
            print(f"\n{'='*60}")
            print("WORKFLOW COMPLETE")
            print(f"{'='*60}")
            
        except Exception as e:
            print(f"\n⚠️  Agent stopped: {str(e)[:100]}...")
            print("Checking for partial results...")
    
    # Run the async streaming
    asyncio.run(run_agent_stream())
    
    # Show files created
    files = FS_BACKEND.ls_info("/")
    print(f"\n📁 Files created:")
    section_files = []
    for f in sorted(files, key=lambda x: x['path']):
        if not f['path'].endswith('test.txt'):
            print(f"  - {f['path']}")
            if f['path'].startswith("/0") and f['path'].endswith(".md"):
                section_files.append(f['path'])
    
    # Manual stitching fallback if Final_Proposal.md is incomplete
    final_proposal = FS_BACKEND.read("/Final_Proposal.md")
    if final_proposal.startswith("Error") or len(final_proposal) < 2000:
        if section_files:
            print(f"\n🔧 Final_Proposal.md incomplete. Stitching {len(section_files)} sections manually...")
            
            from src.tools.file_tools import strip_line_numbers
            
            stitched_content = ""
            for section_path in sorted(section_files):
                content = FS_BACKEND.read(section_path)
                if not content.startswith("Error"):
                    stitched_content += strip_line_numbers(content) + "\n\n---\n\n"
            
            # Write the stitched content
            result = FS_BACKEND.write("/Complete_Proposal.md", stitched_content)
            if not result.error:
                print(f"✅ Created /Complete_Proposal.md ({len(stitched_content)} chars)")
    else:
        # Check for Mermaid diagrams
        from src.tools.file_tools import strip_line_numbers
        proposal_clean = strip_line_numbers(final_proposal)
        
        has_architecture = "```mermaid" in proposal_clean and "graph" in proposal_clean
        has_gantt = "```mermaid" in proposal_clean and "gantt" in proposal_clean
        
        print(f"\n📊 Proposal Analysis:")
        print(f"  - Length: {len(proposal_clean)} characters")
        print(f"  - Architecture Diagram: {'✓ Found' if has_architecture else '✗ Missing'}")
        print(f"  - Gantt Chart: {'✓ Found' if has_gantt else '✗ Missing'}")
            
    print("\n✅ Check workspace/ for:")
    print("   - research_context.md (research findings)")
    print("   - proposal_config.json (section plan)")
    print("   - 01-07_*.md (individual sections)")
    print("   - Final_Proposal.md or Complete_Proposal.md (stitched proposal with Mermaid diagrams)")
