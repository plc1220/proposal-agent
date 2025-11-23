"""
File stitching tool for the Rolling Update mechanism.
Appends content from source files to a target file.
"""
from langchain_core.tools import tool

def strip_line_numbers(content: str) -> str:
    """Remove line numbers from content returned by FS_BACKEND.read."""
    lines = content.split('\n')
    cleaned_lines = []
    for line in lines:
        # Line format is: "    123\t    actual content"
        if '\t' in line:
            cleaned_lines.append(line.split('\t', 1)[1])
        else:
            cleaned_lines.append(line)
    return '\n'.join(cleaned_lines)

@tool
def append_to_report(source_path: str, target_path: str = "/Final_Proposal.md") -> str:
    """
    Append content from source_path to target_path.
    Used in the Rolling Update pattern to stitch proposal sections together.
    
    Args:
        source_path: Path to the source file (e.g., "/01_exec_summary.md")
        target_path: Path to the target file (default: "/Final_Proposal.md")
    
    Returns:
        Success or error message
    """
    from src.config import FS_BACKEND
    
    # Ensure paths start with /
    if not source_path.startswith("/"):
        source_path = "/" + source_path
    if not target_path.startswith("/"):
        target_path = "/" + target_path
    
    try:
        # Read source content
        source_content = FS_BACKEND.read(source_path)
        if source_content.startswith("Error"):
            return f"Failed to read source: {source_content}"
        
        # Strip line numbers
        source_content = strip_line_numbers(source_content)
        
        # Read existing target content (or empty if doesn't exist)
        target_content = FS_BACKEND.read(target_path)
        if target_content.startswith("Error"):
            # File doesn't exist, create it with source content
            result = FS_BACKEND.write(target_path, source_content + "\n\n---\n")
            if result.error:
                return f"Failed to create target: {result.error}"
            return f"✅ Created {target_path} with content from {source_path}"
        
        # Strip line numbers from existing content
        target_content = strip_line_numbers(target_content)
        
        # Append source to target
        new_content = target_content.rstrip() + "\n\n" + source_content + "\n\n---\n"
        
        # Use edit to replace entire file (since write is create-only)
        # We'll use a trick: replace the entire old content with new content
        result = FS_BACKEND.edit(target_path, target_content, new_content, replace_all=False)
        if result.error:
            # If edit fails, try deleting and recreating
            # (This is a workaround for the backend's create-only write)
            return f"Note: Could not append via edit. Manual stitching needed. Sections saved individually."
        
        return f"✅ Appended {source_path} to {target_path}"
        
    except Exception as e:
        return f"Error: {str(e)}"
