"""Debug script to inspect what tools the agent actually has."""
from deepagents import create_deep_agent
from src.config import llm, FS_BACKEND
from src.tools.search_tools import google_grounded_search

print("🔍 Inspecting DeepAgent Configuration\n")

# Create a minimal agent
agent = create_deep_agent(
    model=llm,
    system_prompt="You are a helpful assistant.",
    tools=[google_grounded_search],
    backend=FS_BACKEND
)

print(f"Agent type: {type(agent)}")
print(f"Agent: {agent}\n")

# Try to inspect the graph
if hasattr(agent, 'nodes'):
    print(f"Nodes: {agent.nodes}")
if hasattr(agent, 'get_graph'):
    graph = agent.get_graph()
    print(f"Graph: {graph}")
    if hasattr(graph, 'nodes'):
        print(f"Graph nodes: {list(graph.nodes.keys())}")

# Try a simple invocation to see what happens
print("\n" + "="*60)
print("Testing simple invocation...")
print("="*60 + "\n")

try:
    result = agent.invoke(
        {"messages": [("user", "List the files in the current directory using the ls tool.")]},
        {"recursion_limit": 10}
    )
    
    print(f"\nResult keys: {result.keys()}")
    print(f"\nNumber of messages: {len(result.get('messages', []))}")
    
    for i, msg in enumerate(result.get('messages', []), 1):
        print(f"\n--- Message {i} ({type(msg).__name__}) ---")
        if hasattr(msg, 'content'):
            print(f"Content: {msg.content[:500] if msg.content else '(empty)'}")
        if hasattr(msg, 'tool_calls'):
            print(f"Tool calls: {msg.tool_calls}")
        if hasattr(msg, 'name'):
            print(f"Tool name: {msg.name}")
            
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
