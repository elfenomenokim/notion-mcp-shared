# notion-mcp-shared reference

[Back to the README](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/README.md) · [한국어](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/ko/reference.md)

## Client setup

Set `NOTION_TOKEN` and `NOTION_MCP_AUTH_TOKEN` as in [First use](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/README.md#first-use). Each example in `clients/` holds one `notion` entry. If the config file already exists, add that entry to it instead of replacing the file.

| Client | Config file | Example | `${NAME}` in headers |
|---|---|---|---|
| Claude Code | `claude mcp add`, or `.mcp.json` in a project | `clients/claude-code.json` | replaced with the value (tried 2026-12-26) |
| Codex | `~/.codex/config.toml` | `clients/codex.toml` | names the variables, values are read (tried with 0.180.0) |
| Pi | `~/.pi/agent/mcp.json` | `clients/pi.json` | replaced with the value (tried with 1.11.0) |
| Kimi Code | `~/.kimi-code/mcp.json` | `clients/kimi-code.json` | **sent as written** (tried with 2.11.0) |
| Antigravity | `~/.gemini/config/mcp_config.json` | `clients/antigravity.json` | **treat as sent as written** (not tried here; Google's page shows literal values only) |

For Codex, append the file once: `cat clients/codex.toml >> ~/.codex/config.toml`. If you already have `[mcp_servers.notion]`, replace that block, because two of them are an error.

For Kimi Code, write your Notion token in place of `PASTE_YOUR_NOTION_TOKEN`. The local password still comes from `NOTION_MCP_AUTH_TOKEN`.

For Antigravity, write both values in place of the `PASTE_...` words. The local password is the part after `=` in `~/.secrets/notion-mcp-shared.env`.

A file with a token written in it should be readable only by you: `chmod 600 FILE`. Do not commit it.

## Installer options

```
./install.sh [--name NAME] [--port N] [--secret-file PATH] [--data-dir DIR]
./install.sh --secret [--secret-file PATH]
```

| Option | Default |
|---|---|
| `--name` | `notion-mcp-shared`: the launcher in `~/.local/bin` and the service name |
| `--port` | `58983` |
| `--secret-file` | `~/.secrets/notion-mcp-shared.env` |
| `--data-dir` | `~/.local/share/notion-mcp-shared` |

`--secret` reads the password from standard input and refuses to replace an existing file. The value is stored literally, so it may contain `#`, but no spaces or control characters.

The installer stops if the port is not free, or if the launcher or service file already exists. If the service manager refuses to start the service, it removes the files it wrote, so you can fix the cause and run it again. A built bundle is kept and reused. An interrupted build is rebuilt.

On macOS the service is a LaunchAgent named `com.notion.mcp-shared` (`com.notion.NAME` with `--name`). On Linux it is a `systemd --user` unit named `NAME.service`. Over SSH without a login session, Linux needs `loginctl enable-linger $USER`.

## Update or remove

Stop and remove the service on macOS:

```sh
launchctl bootout gui/$(id -u)/com.notion.mcp-shared
rm ~/Library/LaunchAgents/com.notion.mcp-shared.plist ~/.local/bin/notion-mcp-shared
```

On Linux:

```sh
systemctl --user disable --now notion-mcp-shared
rm ~/.config/systemd/user/notion-mcp-shared.service ~/.local/bin/notion-mcp-shared
systemctl --user daemon-reload
```

**To update**, then run `git pull`, delete the old build with `rm -r ~/.local/share/notion-mcp-shared/runtime`, and run `./install.sh`. Your password file stays. A second copy installed with `--name` uses the same build unless you gave it its own `--data-dir`.

**To remove everything**, also run:

```sh
rm -r ~/.local/share/notion-mcp-shared
rm ~/.secrets/notion-mcp-shared.env
```

Then remove the `notion` entry from your clients. In Claude Code: `claude mcp remove notion -s user`.

## If it does not work

| What you see | Cause and fix |
|---|---|
| `Port N is not free` | Something else listens there. Pick another `--port` and use it in the client config. |
| `Refusing to replace existing ...` | A launcher or service of that name exists. Update it as above, or pick another `--name`. |
| Connection refused | The service is not running. macOS: `launchctl print gui/$(id -u)/com.notion.mcp-shared` and the logs in `~/Library/Logs/notion-mcp-shared/`. Linux: `systemctl --user status notion-mcp-shared` and `journalctl --user -u notion-mcp-shared`. |
| 401, missing or invalid Notion token | The `Notion-Token` header is absent or does not start with `ntn_` or `secret_`. A literal `${NOTION_TOKEN}` also gives this. |
| 403, invalid bearer token | `NOTION_MCP_AUTH_TOKEN` differs from the value in the password file. |
| Notion returns 401 | The Notion token is wrong or revoked. |
| A page is not found, or search returns nothing | The page is not listed under the connection's **Content access** in Notion. |

To check the service without calling Notion:

```sh
curl -s -H "Authorization: Bearer $NOTION_MCP_AUTH_TOKEN" -H 'Notion-Token: ntn_placeholder_no_api_call' \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"check","version":"0"}}}' \
  http://127.0.0.1:58983/mcp
```

The answer contains `"serverInfo":{"name":"Notion API"`.

## How it works

The `Authorization: Bearer` header lets a client into the local service. The `Notion-Token` header picks the Notion account for that request. The service holds no account token.

- The password is read from a file only if it is a regular file, yours, mode `0600` or stricter and has one hard link. It is passed in the environment, so it does not appear in `ps`.
- `NOTION_TOKEN`, `AUTH_TOKEN` and similar inherited values are cleared before the server starts.
- A missing build, password file or Node.js ends the start with exit status 78.

## Other ways to do this

| | Remote Notion MCP | Official server, run by you | This project |
|---|---|---|---|
| Where it runs | Notion | your machine, a process you start | your machine, a service |
| Sign-in | OAuth in a browser | integration token | integration token per client |
| Tools | Notion's current tools, with search across connected apps | 24 from the Notion API | the same 24 |
| Support by Notion | yes | not actively maintained | not affiliated |

- Choose [Remote Notion MCP](https://developers.notion.com/docs/mcp) if you can sign in with a browser.
- Run the [official server](https://github.com/makenotion/notion-mcp-server) directly if one client needs it. It can already serve HTTP and take a token per request (`--transport http --enable-token-passthrough`).
- A general bridge such as [mcp-proxy](https://github.com/sparfenyuk/mcp-proxy) switches other stdio servers to HTTP.
- Use this project if you want that official HTTP server installed as a service, with the password kept out of arguments and a fix for stale sessions.

### What this adds to the official server

- A user service that starts at login, with an absolute Node.js path.
- The password handling described above.
- One fix upstream `main` does not have (checked 2026-12-26): an unknown session ID gets HTTP 404, so the client starts a new session. Upstream answers 400.

It adds no tools, OAuth, semantic search or hosting.

## Limits

- The server this runs is no longer actively maintained by Notion, which says it may retire the repository. npm last published 2.7.0 on 2026-12-18.
- The build downloads the pinned source (commit `7189262a`, checksum verified) and its npm packages. The data directory takes about 150 MB.
- `npm audit --omit=dev` on that build reported one moderate and one low issue in upstream's dependencies on 2026-12-26. This project does not change the lockfile.
- Loopback only, no TLS, one user account. Another account on the same machine can reach the port but needs the password.
- There is no Windows installer.
- Tried on 2026-12-26 on macOS: a fresh build in an empty home directory, with the service manager call replaced by a stand-in. The Linux service was last tried on Ubuntu before 2026-11-22.

## Measurements

On Ubuntu Linux with Node.js v22.23.5, saved on 2026-11-17 with upstream 2.6.1. Each stdio process and each of the five HTTP sessions completed `initialize` and `tools/list` and listed 24 tools. RSS is the peak total sampled during the run and one second after.

| stdio MCP processes | Total stdio RSS | Shared server RSS with 5 HTTP sessions |
|---:|---:|---:|
| 1 | 90.50 MiB | 84.64 MiB |
| 3 | 271.04 MiB | 84.64 MiB |
| 5 | 452.17 MiB | 84.64 MiB |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/notion-mcp-shared/main/docs/diagrams/notion-mcp-shared-rss.dark.png">
  <img src="https://raw.githubusercontent.com/elfenomenokim/notion-mcp-shared/main/docs/diagrams/notion-mcp-shared-rss.png" width="560" alt="Peak memory on Linux: one process per client uses 90.5, 271.0 and 452.2 MiB for 1, 3 and 5 clients; one shared process uses 84.6 MiB for 5 clients">
</picture>

The numbers are in [`docs/bench/linux-2026-11-17.json`](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/bench/linux-2026-11-17.json). To repeat it on Linux after installing:

```sh
server_pid=$(systemctl --user show notion-mcp-shared.service -p MainPID --value)
python3 docs/bench/measure.py \
  --node "$(command -v node)" \
  --runtime "$HOME/.local/share/notion-mcp-shared/runtime/bin/cli.mjs" \
  --endpoint http://127.0.0.1:58983/mcp \
  --server-secret "$HOME/.secrets/notion-mcp-shared.env" \
  --server-pid "$server_pid" --counts 1 3 5 \
  --output my-result.json
```

The script uses the placeholder token `ntn_benchmark_no_api_call`, ignores your `NOTION_TOKEN` and calls no Notion API.

## Upstream patches

[`upstream-prs/`](https://github.com/elfenomenokim/notion-mcp-shared/tree/main/upstream-prs) keeps the patch text for `makenotion/notion-mcp-server`. Only the stale-session patch is applied. The schema memory fix is upstream's own since 2.6.0. No pull request is open.
