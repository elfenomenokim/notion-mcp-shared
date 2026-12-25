# notion-mcp-shared

This directory contains the public source package for a local shared Notion MCP HTTP service.

## Set up for a user

Goal: a local shared Notion MCP service on `http://127.0.0.1:58983/mcp` that the user's AI client can call.

1. Check what is present (each must print a version or `ok`):
   - `node --version` (v20+), `npm --version`, `python3 --version`, `curl --version`, `tar --version`.
   - Missing Node: on macOS `brew install node`; on Linux install `nodejs npm` with the system package manager, or use fnm (`curl -fsSL https://fnm.vercel.app/install | bash`).
   - Linux only: `systemctl --user status` must not say "Failed to connect to bus" (a login session or `loginctl enable-linger $USER` is needed).
   - `launchctl list | grep notion` or `systemctl --user list-units | grep notion`: if a service of this name already exists, stop; the installer refuses to replace it.
2. Get the source: `git clone https://github.com/elfenomenokim/notion-mcp-shared && cd notion-mcp-shared`.
3. Create the local service bearer. It is only a local password, so generate it; do not ask the user:
   `openssl rand -hex 24 | ./install.sh --secret` prints `Created private secret file: ~/.secrets/notion-mcp-shared.env`.
4. Install the service: `./install.sh` (first run downloads and builds the pinned upstream, a few minutes) ends with
   `Installed notion-mcp-shared at http://127.0.0.1:58983/mcp.`. Use `--name NAME --port N` to run a second copy.
5. Only the person can do this. Say exactly: "https://app.notion.com/developers/connections 에서 API token 방식의 internal connection을 만들고, Configuration 탭의 token(`ntn_`으로 시작)을 알려주세요. 그다음 Content access 탭에서 AI가 쓸 페이지를 골라 주세요. 읽기만 허용하려면 Update content와 Insert content를 끄세요."
   Put the token in the client's environment as `NOTION_TOKEN`, never in a service file or a command line. Copy the matching file from `clients/` into the client's MCP config; the client also needs `NOTION_MCP_AUTH_TOKEN` set to the value after `=` in `~/.secrets/notion-mcp-shared.env`.
   Kimi Code and Antigravity send header text as written: their examples hold `PASTE_...` words that the person replaces with the real values.
6. Prove it without a Notion call (a placeholder token has the right prefix, so nothing reaches Notion):
   ```sh
   S=$(sed 's/^NOTION_MCP_AUTH_TOKEN=//' ~/.secrets/notion-mcp-shared.env)
   curl -s -H "Authorization: Bearer $S" -H 'Notion-Token: ntn_placeholder_no_api_call' \
     -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
     -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"check","version":"0"}}}' \
     http://127.0.0.1:58983/mcp
   ```
   The answer contains `"serverInfo":{"name":"Notion API"`. Then, in the client, ask it to run `API-get-self`; it returns the integration's bot user.
7. If it fails, in this order:
   - `curl: (7) ... refused`: the service is not running. macOS: `launchctl print gui/$(id -u)/com.notion.mcp-shared`; Linux: `systemctl --user status notion-mcp-shared`; logs are in `~/Library/Logs/notion-mcp-shared/` or `journalctl --user -u notion-mcp-shared`.
   - HTTP 401 `missing Notion token` or `not a valid Notion integration token`: the `Notion-Token` header is absent or does not start with `ntn_` or `secret_`.
   - HTTP 403 `Invalid bearer token`: the bearer differs from the one in the secret file.
   - Installer says `Port N is not free`: another program listens there; pick `--port`.
   - Installer says `Refusing to replace existing ...`: a service or launcher of that name exists; pick `--name`, do not delete it.
   - `API-get-self` returns 401 from Notion: the integration token is wrong or revoked; ask the person for a new one.
   - A page cannot be found: the person has not added it under the connection's Content access (step 5).

## Layout

- `install.sh` installs one user service on macOS or Linux.
- `notion-mcp-shared-server.sh` is the shared runtime launcher.
- `build-notion-bundle.sh` pins and builds the upstream Notion MCP server.
- `clients/` contains client configuration examples.
- `docs/bench/` contains measurement and read-only search tools.
- `tests/test_install.py` runs the installer against a throwaway home: `python3 -m unittest discover -s tests`.
- `docs/diagrams/` contains the pictures (PNG for the READMEs, SVG for older links) and their descriptions (JSON).
- `upstream-prs/` contains local patch and PR-text drafts.
- `docs/reference.md` section "Other ways to do this" records the comparison with `makenotion/notion-mcp-server`. Re-check it, and the upstream status sentence, when the pinned revision changes.

## Build and install

- Build a bundle into a new directory with `bash build-notion-bundle.sh NEW_DIRECTORY`. The directory
  appears only after a complete build; the installer reuses it only when it holds `bin/cli.mjs` and
  `scripts/notion-openapi.json`.
- Create the local service bearer with `./install.sh --secret` (it reads the value from stdin). The value is written and read
  literally, without shell quoting or unescaping; the installer rejects whitespace and control
  characters and protects only a directory it creates.
- Install the user service with `./install.sh`.
- The installer refuses to replace an existing launcher or service unit.
- Default service URL: `http://127.0.0.1:58983/mcp`.
- Do not put account tokens in service files or arguments.
- Configure each client with its own `NOTION_TOKEN` environment value.

## Documentation and checks

- Record measured values in `docs/bench/` before updating the table in `docs/reference.md` or the chart.
- When a fact in a picture changes, open an issue: the maintainer draws the PNG and SVG files from the JSON description.
- Record demo GIFs only with `vhs-safe demo/FILE.tape` and synthetic data.
- Check shell syntax with `bash -n install.sh notion-mcp-shared-server.sh`.
- Parse JSON examples with Python's `json` module.

## Safety

- Tests and benchmarks must not make Notion API calls unless a task explicitly requests one.
- Use a fake `NOTION_TOKEN` for MCP initialize and tools/list measurements. `docs/bench/measure.py`
  fixes that value and ignores the environment.
- Never print, log, commit, or include service bearer and Notion account tokens in output.
- Keep upstream patch drafts local; do not open PRs or publish packages without a separate owner request.
- The Notion tool surface belongs to upstream. Do not add a Notion API call, tool or spec copy here; this
  project only wraps the upstream server.
- Keep the existing personal service labels out of public examples.

## Code Review Rules

A change is a real defect when it:

- prints, logs, commits or writes a Notion token, service bearer or account value into a service file or an argument.
- makes the installer overwrite an existing launcher or service unit instead of refusing.
- changes the default service URL or port without updating the README and the client examples.
- breaks `bash -n install.sh notion-mcp-shared-server.sh`.
- makes a check or benchmark call the real Notion API, or run with a real token instead of a fake one.
- stops pinning the upstream Notion MCP version in the bundle build, or builds into an existing directory.

Not defects: wording, formatting, comment style, requested extra tests, or a renamed helper.
