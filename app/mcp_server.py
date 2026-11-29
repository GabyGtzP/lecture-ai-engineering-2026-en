"""Lecture 06 glossary and lecture summaries MCP server.

    uv run python -m app.mcp_agent --list-tools
    uv run python -m app.mcp_server --http

The first command lists tools without an API key. The second serves Streamable
HTTP at http://127.0.0.1:8000/mcp.

By default the server waits for input on stdio. MCP clients such as
app.mcp_agent launch it as a subprocess. If run directly, it will wait for input.
The functions registered in Lecture 03 are available through the same protocol
to the learning agent and to other MCP clients.
"""

import argparse
import re

from mcp.server.mcpserver import MCPServer

from app import tools

# Server name and description, shown to clients (distinct from the "glossary" key in the configuration file)
server = MCPServer(
    "aie2026-glossary",
    instructions="Provides the glossary and session key points for AIE2026 (AI Engineering Pilot Course).",
)

# Expose the same function as in Lecture 03 as an MCP tool. Its docstring and type hints become the description
server.tool()(tools.search_glossary)

server.tool()(tools.get_lecture_summary)


@server.tool()
def make_quiz(lecture: int) -> str:
    """Create short review questions from the key points of an available lecture."""
    lecture_path = tools.DATA_DIR / "lectures" / f"{lecture:02d}.md"
    available = sorted(path.stem for path in (tools.DATA_DIR / "lectures").glob("*.md"))
    if lecture < 1 or not lecture_path.is_file():
        return (
            f"Cannot make a quiz for Lecture {lecture:02d}: lecture material is unavailable. "
            f"Available lectures: {', '.join(available)}."
        )

    text = lecture_path.read_text(encoding="utf-8")
    topics = re.findall(r"^\d+\.\s+\*\*(.+?)\*\*", text, flags=re.MULTILINE)
    if not topics:
        return f"Cannot make a quiz for Lecture {lecture:02d}: no key points were found."

    questions = [
        f"{number}. Explain the key idea behind {topic}."
        for number, topic in enumerate(topics, 1)
    ]
    return f"Quiz for Lecture {lecture:02d}\n" + "\n".join(questions)


def main() -> None:
    parser = argparse.ArgumentParser(description="Glossary MCP server")
    parser.add_argument("--http", action="store_true", help="Start with Streamable HTTP (default: stdio)")
    args = parser.parse_args()
    if args.http:
        print("Starting the MCP server at http://127.0.0.1:8000/mcp (Ctrl+C to stop)")
        server.run(transport="streamable-http")
    else:
        # With stdio, standard output carries protocol messages, so do not print to it
        server.run()


if __name__ == "__main__":
    main()
