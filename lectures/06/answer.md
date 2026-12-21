# Lecture 06 answers

## Exercises

### STEP 1 — List the tools from the glossary server

1. Ran `uv run python -m app.agent --list-tools`. The Lecture 05 agent exposed
   search_materials.
2. Ran `uv run python -m app.mcp_agent --list-tools`. It started the glossary
   server with `uv run python -m app.mcp_server` and exposed
   glossary_search_glossary.
3. The tool name, description, and query argument were listed. The glossary_
   prefix came from the server's name in mcp_servers.json.

**Tool name in STEP 1:** glossary_search_glossary

### STEP 2 — Ask a question and inspect the tool call

Ran:

```bash
uv run python -m app.mcp_agent --trace "What are the three homework levels in the AIE2026 course?"
```

The original trace line was: [tool call] glossary_search_glossary({'query': 'homework levels'})

The server returned the matching glossary entry, and the trace reported two
model responses: one to call the tool and one after receiving its result.

### STEP 3 — Add and use the published fetch server

1. Added fetch to app/mcp_servers.json, using the pinned
   mcp-server-fetch==2026.11.11 version and --no-readability-js.
2. Ran `uv run python -m app.mcp_agent --list-tools`. The output confirmed
   [server] fetch: starting with command and listed fetch_fetch.
3. Asked the agent to summarize the MCP website. It fetched the public URL
   successfully and returned a three-line summary.

The original trace line was: [tool call] fetch_fetch({'url': 'https://modelcontextprotocol.io/'})

### STEP 4 — Connect to AWS Knowledge

1. Added the AWS Knowledge endpoint to app/mcp_servers.json:
   https://knowledge-mcp.global.api.aws.
2. The tool-list output confirmed the agent connected to the URL and listed
   tools with the aws_ prefix.
3. Asked about Amazon S3 versioning. The AWS search tool returned documentation
   results, and the agent summarized that versioning preserves prior object
   versions and uses a delete marker for a deletion.

The original trace line was: [tool call] aws_aws___search_documentation({'search_phrase': 'Amazon S3 versioning overview', 'topics': ['general']})

### Provider and risk checks

Checked the provider documentation on 2026-11-29:

- The fetch server is published in the MCP project's
  [official server repository](https://github.com/modelcontextprotocol/servers/tree/main/src/fetch).
  Its README warns that fetching can pose a risk to local or internal resources.
  The defaults refuse private, loopback, and other non-public addresses and
  check redirects; --allow-private-ips disables that protection. I did not
  enable that option.
- AWS Knowledge is an AWS-hosted remote MCP server, documented on the
  [AWS Labs server page](https://awslabs.github.io/mcp/servers/aws-knowledge-mcp-server).
  Unlike fetch, it receives requests remotely, so tool inputs are sent to AWS.

The fetch command uses the documented defaults and the server version is
pinned in the configuration.

## Homework

- **Levels completed:** Basic, Implementation, and Advanced

### Basic

1. Registered tools.get_lecture_summary in app/mcp_server.py; I did not
   change the agent implementation.
2. Ran `uv run python -m app.mcp_agent --list-tools`. It listed
   glossary_get_lecture_summary.
3. Asked, “What will we learn in Lecture 02?” The trace showed:

   [tool call] glossary_get_lecture_summary({'lecture': 2})

4. The tool returned the Lecture 02 summary and the agent answered about
   Fine-Tuning and LoRA. The original test run at this stage passed all
   **21 tests**.

### Implementation

1. app/tools.py did not contain the make_quiz function from the earlier
   lecture, so I implemented a small quiz tool directly in
   app/mcp_server.py.
2. The tool reads the requested lecture's key-point headings from
   data/lectures/NN.md and turns each heading into a short recall question.
   This keeps the questions based on the course materials rather than
   inventing lecture topics.
3. If the lecture number is below 1 or its file is missing, the tool uses
   return with a clear message and the available lecture numbers. It does
   not raise an exception for expected invalid input.
4. Registered it with server.tool()(make_quiz). The tool list showed
   glossary_make_quiz with an integer lecture argument.
5. Asked for a quiz for Lecture 02. The trace showed:

   - [tool call] glossary_make_quiz({'lecture': 2})
   - [tool return] glossary_make_quiz -> Quiz for Lecture 02
   - 1. Explain the key idea behind Pretraining and fine-tuning.
   - 2. Explain the key idea behind Suitable …

6. Asked for an unavailable lecture as required:

   ```bash
   uv run python -m app.mcp_agent --trace "Make a quiz for Lecture 99."
   ```

   The original trace lines were:

   - [tool call] glossary_make_quiz({'lecture': 99})
   - [tool return] glossary_make_quiz -> Cannot make a quiz for Lecture 99: lecture material is unavailable. Available lectures: 01, 02, 03, 04, 06.…

7. To compare error handling, I temporarily changed that validation branch to
   raise ValueError(...), repeated the same trace, and restored the
   return implementation. The model then received:

   [tool error] glossary_make_quiz -> Error executing tool make_quiz

   It did not receive the validation message as a normal result and tried a
   second tool, glossary_get_lecture_summary. With return, the validation
   message arrived directly as [tool return], so the model could explain
   which lecture numbers are available. This is why the implementation uses
   return for an expected out-of-range request.

### Advanced

1. Chose VS Code and consulted its official MCP configuration documentation
   on **2026-11-29**:
   [Add and use MCP servers in VS Code](https://code.visualstudio.com/docs/agent-customization/mcp-servers)
   and the linked
   [MCP configuration reference](https://code.visualstudio.com/docs/agents/reference/mcp-configuration).
2. Compared that setup with this project's app/mcp_servers.json:

   | Research question | VS Code Copilot configuration | This project |
   |---|---|---|
   | Where does it go? | Add it with **Chat: Open Customizations → MCP Servers → Add Server**, or edit a native configuration file: workspace-root .mcp.json for a team-shared workspace configuration, or $COPILOT_HOME/mcp-config.json (default ~/.copilot/mcp-config.json) for Copilot Global. | app/mcp_servers.json, loaded by app/mcp_agent.py. |
   | How does it start a local server? | Use a stdio entry with command and optional args, for example {"type":"stdio","command":"uv","args":["run","python","-m","app.mcp_server"]}. | Set command and args; the client starts that process over stdio. This project's format infers stdio from command and omits type. |
   | How does it connect by URL? | Use an HTTP entry with type: "http" and url. | Set url; the client connects to that remote endpoint. This project's format infers HTTP from url and omits type. |
   | Where does the configuration apply? | .mcp.json applies to that workspace and can be shared with its team. Copilot Global applies across workspaces on the same host; it is not automatically synchronized across machines. | The configuration is project-local and applies to this agent when it loads this file. |

3. The two formats use the same top-level mcpServers concept and equivalent
   command/URL connection choices, but their file destinations differ and
   VS Code's current portable format explicitly declares the transport type.
   The current documentation warns not to start a new Copilot setup in
   .vscode/mcp.json; that is a deprecated Local-harness format.
4. This was a documentation-only research step; I did not install or configure
   another VS Code server.

### Final verification

- `uv run pytest -q tests/test_mcp_server.py`: **8 passed**.
- `uv run pytest -q`: **23 passed**.
- The invalid Lecture 99 path was verified with the actual model trace, not
  only by calling the Python function directly.
