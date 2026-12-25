# notion-mcp-shared 참고 문서

[README로 돌아가기](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/README.ko.md) · [English](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/reference.md)

## 클라이언트 설정

[처음 쓰기](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/README.ko.md#처음-쓰기)처럼 `NOTION_TOKEN`과 `NOTION_MCP_AUTH_TOKEN`을 설정합니다. `clients/`의 예제에는 `notion` 항목 하나가 들어 있습니다. 설정 파일이 이미 있으면 파일을 덮어쓰지 말고 이 항목만 넣으세요.

| 클라이언트 | 설정 파일 | 예제 | 헤더의 `${NAME}` |
|---|---|---|---|
| Claude Code | `claude mcp add` 또는 프로젝트의 `.mcp.json` | `clients/claude-code.json` | 값으로 바꿔 보냄 (2026-12-26 확인) |
| Codex | `~/.codex/config.toml` | `clients/codex.toml` | 변수 이름을 적고 값은 Codex가 읽음 (0.180.0 확인) |
| Pi | `~/.pi/agent/mcp.json` | `clients/pi.json` | 값으로 바꿔 보냄 (1.11.0 확인) |
| Kimi Code | `~/.kimi-code/mcp.json` | `clients/kimi-code.json` | **글자 그대로 보냄** (2.11.0 확인) |
| Antigravity | `~/.gemini/config/mcp_config.json` | `clients/antigravity.json` | **글자 그대로 보낸다고 보고 쓰세요** (여기서 실행해 보지 않음. Google 문서에는 값을 직접 적은 예만 있음) |

Codex는 `cat clients/codex.toml >> ~/.codex/config.toml`을 한 번만 실행합니다. `[mcp_servers.notion]`이 이미 있으면 그 부분을 바꾸세요. 같은 항목이 두 개면 오류가 납니다.

Kimi Code는 `PASTE_YOUR_NOTION_TOKEN` 자리에 Notion 토큰을 직접 적습니다. 로컬 비밀번호는 `NOTION_MCP_AUTH_TOKEN`에서 읽습니다.

Antigravity는 `PASTE_...` 두 자리에 값을 모두 직접 적습니다. 로컬 비밀번호는 `~/.secrets/notion-mcp-shared.env`에서 `=` 뒤의 값입니다.

토큰을 직접 적은 파일은 나만 읽게 하고(`chmod 600 파일`), 커밋하지 마세요.

## 설치 옵션

```
./install.sh [--name NAME] [--port N] [--secret-file PATH] [--data-dir DIR]
./install.sh --secret [--secret-file PATH]
```

| 옵션 | 기본값 |
|---|---|
| `--name` | `notion-mcp-shared` (`~/.local/bin`의 실행 파일 이름이자 서비스 이름) |
| `--port` | `58983` |
| `--secret-file` | `~/.secrets/notion-mcp-shared.env` |
| `--data-dir` | `~/.local/share/notion-mcp-shared` |

`--secret`은 표준 입력에서 비밀번호를 읽고, 파일이 이미 있으면 바꾸지 않습니다. 값은 그대로 저장하므로 `#`은 써도 되지만 공백과 제어 문자는 안 됩니다.

포트가 사용 중이거나 실행 파일이나 서비스 파일이 이미 있으면 설치를 멈춥니다. 서비스 관리자가 시작을 거절하면 이번에 만든 파일을 지우므로, 원인을 고치고 다시 실행하면 됩니다. 빌드한 결과는 남겨 두고 다시 씁니다. 중간에 끊긴 빌드는 처음부터 다시 합니다.

macOS에서는 `com.notion.mcp-shared`라는 LaunchAgent입니다(`--name`을 주면 `com.notion.NAME`). Linux에서는 `NAME.service`라는 `systemd --user` 서비스입니다. 로그인 세션 없이 SSH로 쓰는 Linux는 `loginctl enable-linger $USER`가 필요합니다.

## 업데이트와 삭제

macOS에서 서비스를 멈추고 지웁니다.

```sh
launchctl bootout gui/$(id -u)/com.notion.mcp-shared
rm ~/Library/LaunchAgents/com.notion.mcp-shared.plist ~/.local/bin/notion-mcp-shared
```

Linux에서는 이렇게 합니다.

```sh
systemctl --user disable --now notion-mcp-shared
rm ~/.config/systemd/user/notion-mcp-shared.service ~/.local/bin/notion-mcp-shared
systemctl --user daemon-reload
```

**업데이트하려면** 이어서 `git pull`을 하고, `rm -r ~/.local/share/notion-mcp-shared/runtime`으로 이전 빌드를 지운 뒤 `./install.sh`를 실행합니다. 비밀번호 파일은 그대로 씁니다. `--name`으로 하나 더 설치했다면 `--data-dir`을 따로 주지 않은 한 같은 빌드를 씁니다.

**전부 지우려면** 이어서 실행합니다.

```sh
rm -r ~/.local/share/notion-mcp-shared
rm ~/.secrets/notion-mcp-shared.env
```

그다음 클라이언트에서 `notion` 항목을 지웁니다. Claude Code는 `claude mcp remove notion -s user`입니다.

## 잘 안 될 때

| 보이는 것 | 원인과 해결 |
|---|---|
| `Port N is not free` | 다른 프로그램이 그 포트를 씁니다. 다른 `--port`를 고르고 클라이언트 설정에도 같은 번호를 적으세요. |
| `Refusing to replace existing ...` | 같은 이름의 실행 파일이나 서비스가 있습니다. 위 순서로 업데이트하거나 다른 `--name`을 쓰세요. |
| 연결이 거절됨 | 서비스가 꺼져 있습니다. macOS는 `launchctl print gui/$(id -u)/com.notion.mcp-shared`와 `~/Library/Logs/notion-mcp-shared/`의 로그를, Linux는 `systemctl --user status notion-mcp-shared`와 `journalctl --user -u notion-mcp-shared`를 보세요. |
| 401, Notion 토큰이 없거나 잘못됨 | `Notion-Token` 헤더가 없거나 `ntn_`, `secret_`으로 시작하지 않습니다. `${NOTION_TOKEN}`이 글자 그대로 가도 이 오류가 납니다. |
| 403, bearer 토큰이 잘못됨 | `NOTION_MCP_AUTH_TOKEN`이 비밀번호 파일의 값과 다릅니다. |
| Notion이 401을 돌려줌 | Notion 토큰이 틀렸거나 폐기됐습니다. |
| 페이지를 못 찾거나 검색 결과가 없음 | Notion의 connection **Content access**에 그 페이지가 없습니다. |

Notion을 호출하지 않고 서비스만 확인하려면 이렇게 합니다.

```sh
curl -s -H "Authorization: Bearer $NOTION_MCP_AUTH_TOKEN" -H 'Notion-Token: ntn_placeholder_no_api_call' \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"check","version":"0"}}}' \
  http://127.0.0.1:58983/mcp
```

답에 `"serverInfo":{"name":"Notion API"`가 있으면 됩니다.

## 동작 방식

`Authorization: Bearer` 헤더는 로컬 서비스에 들어오는 열쇠입니다. `Notion-Token` 헤더는 그 요청에 쓸 Notion 계정을 고릅니다. 서비스는 계정 토큰을 갖지 않습니다.

- 비밀번호 파일은 일반 파일이고, 내 소유이며, 권한이 `0600` 이하이고, 하드 링크가 하나일 때만 읽습니다. 값은 환경 변수로 넘기므로 `ps`에 보이지 않습니다.
- 물려받은 `NOTION_TOKEN`, `AUTH_TOKEN` 같은 값은 서버를 켜기 전에 지웁니다.
- 빌드 결과, 비밀번호 파일, Node.js 가운데 하나라도 없으면 종료 코드 78로 끝납니다.

## 다른 방법

| | Remote Notion MCP | 공식 서버를 직접 실행 | 이 프로젝트 |
|---|---|---|---|
| 실행 위치 | Notion | 내 컴퓨터, 직접 켜는 프로세스 | 내 컴퓨터, 서비스 |
| 로그인 | 브라우저에서 OAuth | integration 토큰 | 클라이언트별 integration 토큰 |
| 도구 | Notion의 최신 도구, 연결 앱 검색 포함 | Notion API에서 만든 24개 | 같은 24개 |
| Notion의 지원 | 있음 | 적극적으로 관리하지 않음 | 관계없음 |

- 브라우저로 로그인할 수 있으면 [Remote Notion MCP](https://developers.notion.com/docs/mcp)를 고르세요.
- 클라이언트 하나만 쓴다면 [공식 서버](https://github.com/makenotion/notion-mcp-server)를 직접 실행하세요. HTTP와 요청별 토큰은 공식 서버에도 있습니다(`--transport http --enable-token-passthrough`).
- 다른 stdio 서버를 HTTP로 바꾸려면 [mcp-proxy](https://github.com/sparfenyuk/mcp-proxy) 같은 범용 도구가 있습니다.
- 공식 HTTP 서버를 서비스로 설치하고, 비밀번호를 실행 인자에 남기지 않고, 끊긴 세션 문제까지 고쳐 쓰려면 이 프로젝트를 쓰세요.

### 공식 서버에 더하는 것

- 로그인할 때 켜지는 사용자 서비스. Node.js는 절대 경로로 부릅니다.
- 위에 적은 비밀번호 처리.
- upstream `main`에 없는 수정 하나(2026-12-26 확인). 모르는 세션 ID에 HTTP 404를 돌려주므로 클라이언트가 세션을 새로 만듭니다. upstream은 400을 돌려줍니다.

도구, OAuth, 의미 검색, 호스팅은 더하지 않습니다.

## 한계

- 여기서 돌리는 서버는 Notion이 적극적으로 관리하지 않으며 저장소를 닫을 수 있다고 밝혔습니다. npm의 마지막 배포는 2026-12-18의 2.7.0입니다.
- 빌드할 때 고정한 소스(commit `7189262a`, 체크섬 확인)와 npm 패키지를 받습니다. 데이터 폴더는 약 150 MB입니다.
- 2026-12-26에 이 빌드에서 `npm audit --omit=dev`를 실행하니 upstream 의존성에 moderate 1건, low 1건이 나왔습니다. 이 프로젝트는 lockfile을 바꾸지 않습니다.
- loopback에서만 받고 TLS가 없으며 사용자 한 명을 위한 구성입니다. 같은 컴퓨터의 다른 계정도 포트에는 닿지만 비밀번호가 있어야 합니다.
- Windows 설치 스크립트는 없습니다.
- 2026-12-26에 macOS의 빈 홈 디렉터리에서 새로 빌드해 확인했습니다. 서비스 관리자 호출은 가짜로 대체했습니다. Linux 서비스는 2026-11-22 이전에 Ubuntu에서 마지막으로 실행했습니다.

## 측정값

Ubuntu Linux, Node.js v22.23.5, upstream 2.6.1로 2026-11-17에 저장한 값입니다. stdio 프로세스와 HTTP 세션 5개가 각각 `initialize`와 `tools/list`를 끝내고 도구 24개를 받았습니다. RSS는 실행 중과 끝난 뒤 1초까지 잰 최댓값의 합입니다.

| stdio MCP 프로세스 | stdio 전체 RSS | HTTP 세션 5개를 처리한 공유 서버 RSS |
|---:|---:|---:|
| 1개 | 90.50 MiB | 84.64 MiB |
| 3개 | 271.04 MiB | 84.64 MiB |
| 5개 | 452.17 MiB | 84.64 MiB |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/notion-mcp-shared/main/docs/diagrams/notion-mcp-shared-rss.ko.dark.png">
  <img src="https://raw.githubusercontent.com/elfenomenokim/notion-mcp-shared/main/docs/diagrams/notion-mcp-shared-rss.ko.png" width="560" alt="Linux에서 가장 많이 쓴 메모리: 클라이언트마다 프로세스를 띄우면 1, 3, 5개일 때 90.5, 271.0, 452.2 MiB, 공유 프로세스 하나로는 5개일 때 84.6 MiB">
</picture>

원자료는 [`docs/bench/linux-2026-11-17.json`](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/bench/linux-2026-11-17.json)입니다. Linux에 설치한 뒤 다시 재려면 이렇게 합니다.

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

이 스크립트는 가짜 토큰 `ntn_benchmark_no_api_call`을 쓰고, 내 `NOTION_TOKEN`은 무시하며, Notion API를 호출하지 않습니다.

## upstream 패치

[`upstream-prs/`](https://github.com/elfenomenokim/notion-mcp-shared/tree/main/upstream-prs)에는 `makenotion/notion-mcp-server`용 패치 글이 있습니다. 끊긴 세션 패치만 적용합니다. 스키마 메모리 문제는 2.6.0부터 upstream이 직접 고쳤습니다. 열어 둔 pull request는 없습니다.
