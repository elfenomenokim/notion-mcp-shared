<div align="center">

<img src="https://raw.githubusercontent.com/elfenomenokim/notion-mcp-shared/main/docs/logo.svg" width="96" height="96" alt="notion-mcp-shared logo">

# notion-mcp-shared

**Run one Notion MCP server for all your AI coding sessions.**

[한국어](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/README.ko.md) · [Install](#install) · [First use](#first-use) · [Reference](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/reference.md)

[![tests](https://github.com/elfenomenokim/notion-mcp-shared/actions/workflows/tests.yml/badge.svg)](https://github.com/elfenomenokim/notion-mcp-shared/actions/workflows/tests.yml)
[![license](https://img.shields.io/github/license/elfenomenokim/notion-mcp-shared)](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/LICENSE)

</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/notion-mcp-shared/main/docs/diagrams/notion-mcp-shared.dark.png">
    <img src="https://raw.githubusercontent.com/elfenomenokim/notion-mcp-shared/main/docs/diagrams/notion-mcp-shared.png" width="560" alt="Claude Code, Codex and Kimi Code connect to one local service instead of starting one process each. Each client sends its own token, and Notion answers for that account.">
  </picture>
</p>

With the usual stdio setup, every Claude Code or Codex session starts its own copy of the Notion MCP server. This installs the official [notion-mcp-server](https://github.com/makenotion/notion-mcp-server) once, as a background service on your machine that all of them connect to.

Use it to:

- keep one Notion MCP process, however many sessions are open
- use different Notion accounts from different clients, because each client sends its own token
- have the server start at login, on macOS or Linux

## Why use it

- **Less memory.** On Linux, five separate copies peaked at 452 MiB. One shared service with five sessions peaked at 85 MiB ([measured 2026-11-17](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/reference.md#measurements)).
- **Same 24 tools.** The tools are the official server's, unchanged.
- **No Notion token in the service.** It keeps only a local password, in a file that only you can read.
- **It refuses instead of overwriting.** A busy port (pick another with `--port`), an existing service or a password file that others can read stops it with a message.

If you can sign in to Notion in a browser, its hosted [Remote Notion MCP](https://developers.notion.com/docs/mcp) needs no local server at all, and it is the one Notion actively supports. This project is for when you want a local server with an API token. See [which to choose](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/reference.md#other-ways-to-do-this).

## Install

You need macOS or Linux with Node.js 20 or newer, npm, Python 3, git, curl, tar, openssl and an MCP client. Windows is not supported.

Know this first: Notion says it no longer actively maintains the server this runs and may retire its repository ([upstream notice](https://github.com/makenotion/notion-mcp-server#readme), checked 2026-12-26).

```sh
git clone https://github.com/elfenomenokim/notion-mcp-shared
cd notion-mcp-shared
openssl rand -hex 24 | ./install.sh --secret
./install.sh
```

The second-to-last line makes the local password. The last one downloads the official server, builds it and starts the service. It ends with `Installed notion-mcp-shared at http://127.0.0.1:58983/mcp.`

## First use

1. In [Notion's developer portal](https://app.notion.com/developers/connections), create a connection with an API token (workspace owners only). Copy the token from **Configuration**; it starts with `ntn_`. Under **Content access**, pick the pages the assistant may use. It can edit and add to them too, unless you turn off **Update content** and **Insert content** under **Configuration**.

2. In a terminal, set both values. Start your client from this terminal; one that is already open does not see them.

```sh
export NOTION_TOKEN=ntn_paste_yours_here
export NOTION_MCP_AUTH_TOKEN="$(sed 's/^NOTION_MCP_AUTH_TOKEN=//' ~/.secrets/notion-mcp-shared.env)"
```

A new terminal needs them again. To keep them, add the two lines to your shell profile, which stores the token there in plain text.

3. Add the server to Claude Code. Keep the single quotes, so the file stores the names and not the values. If you already have a server called `notion`, this replaces its job: remove it first with `claude mcp remove notion`.

```sh
claude mcp add --transport http --scope user notion http://127.0.0.1:58983/mcp \
  --header 'Authorization: Bearer ${NOTION_MCP_AUTH_TOKEN}' \
  --header 'Notion-Token: ${NOTION_TOKEN}'
claude mcp list
```

You should see `notion: http://127.0.0.1:58983/mcp (HTTP) - ✔ Connected`.

4. Run `claude` in the same terminal and ask it to "search Notion". `Connected` shows only that the local service answers. A search shows that your Notion token and page access work.

For Codex, Pi, Kimi Code or Antigravity, see [client setup](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/reference.md#client-setup). Kimi Code and Antigravity need the values written into their config file.

## Before you use it

- This project pins version 2.7.0 of the Notion server.
- The service is for one person on one machine. It listens on `127.0.0.1` only, without TLS.
- Running `./install.sh` again refuses to replace your service. To update or remove it, follow [these steps](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/reference.md#update-or-remove).
- Desktop apps started from an icon may not see values you set in a terminal.

[Changelog](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/CHANGELOG.md) · [Contributing](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/CONTRIBUTING.md) · [Security](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/SECURITY.md) · [Report a problem](https://github.com/elfenomenokim/notion-mcp-shared/issues/new/choose)

---

If it gave your machine some memory back, a [star](https://github.com/elfenomenokim/notion-mcp-shared) helps other people find it.

[MIT License](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/LICENSE). An unofficial community project, not affiliated with Notion.
