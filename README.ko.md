<div align="center">

<img src="https://raw.githubusercontent.com/elfenomenokim/notion-mcp-shared/main/docs/logo.svg" width="96" height="96" alt="notion-mcp-shared logo">

# notion-mcp-shared

**AI 세션이 몇 개든 Notion MCP 서버는 하나만 띄웁니다.**

[English](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/README.md) · [설치](#설치) · [처음 쓰기](#처음-쓰기) · [참고 문서](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/ko/reference.md)

[![tests](https://github.com/elfenomenokim/notion-mcp-shared/actions/workflows/tests.yml/badge.svg)](https://github.com/elfenomenokim/notion-mcp-shared/actions/workflows/tests.yml)
[![license](https://img.shields.io/github/license/elfenomenokim/notion-mcp-shared)](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/LICENSE)

</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/notion-mcp-shared/main/docs/diagrams/notion-mcp-shared.ko.dark.png">
    <img src="https://raw.githubusercontent.com/elfenomenokim/notion-mcp-shared/main/docs/diagrams/notion-mcp-shared.ko.png" width="560" alt="Claude Code, Codex, Kimi Code가 프로세스를 따로 띄우지 않고 로컬 서비스 하나에 연결합니다. 클라이언트마다 자기 토큰을 보내고 Notion은 그 계정으로 응답합니다.">
  </picture>
</p>

보통의 stdio 설정에서는 Claude Code나 Codex 세션을 열 때마다 Notion MCP 서버가 하나씩 더 뜹니다. notion-mcp-shared는 공식 [notion-mcp-server](https://github.com/makenotion/notion-mcp-server)를 내 컴퓨터의 백그라운드 서비스 하나로 설치합니다. 모든 세션이 그 하나에 연결합니다.

이럴 때 씁니다.

- 세션을 몇 개 열든 Notion MCP 프로세스는 하나만 두고 싶을 때
- 클라이언트마다 다른 Notion 계정을 쓸 때
- 로그인하면 서버가 알아서 켜지게 하고 싶을 때 (macOS, Linux)

## 왜 쓰나

- **메모리를 덜 씁니다.** Linux에서 따로 띄운 5개는 최대 452 MiB를 썼습니다. 하나를 세션 5개가 함께 쓰면 85 MiB였습니다([2026-11-17 측정](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/ko/reference.md#측정값)).
- **도구는 그대로입니다.** 공식 서버의 도구 24개를 고치지 않고 씁니다.
- **서비스는 Notion 토큰을 갖지 않습니다.** 나만 읽는 파일에 로컬 비밀번호 하나만 둡니다.
- **덮어쓰지 않고 멈춥니다.** 포트가 사용 중이거나(`--port`로 바꿉니다), 서비스가 이미 있거나, 비밀번호 파일을 남이 읽을 수 있으면 이유를 알리고 멈춥니다.

브라우저로 Notion에 로그인할 수 있다면 Notion이 운영하는 [Remote Notion MCP](https://developers.notion.com/docs/mcp)가 더 낫습니다. 내 컴퓨터에 서버를 둘 필요가 없고, Notion이 현재 지원하는 방식입니다. 이 프로젝트는 API 토큰을 쓰는 로컬 서버가 필요할 때를 위한 것입니다. [어느 쪽을 고를지](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/ko/reference.md#다른-방법)를 보세요.

## 설치

macOS나 Linux가 필요합니다. Windows는 지원하지 않습니다. Node.js 20 이상, npm, Python 3, git, curl, tar, openssl, 그리고 MCP를 쓰는 AI 클라이언트가 있어야 합니다.

먼저 알아 두세요. Notion은 여기서 실행하는 공식 서버를 이제 적극적으로 관리하지 않으며, 저장소를 닫을 수 있다고 밝혔습니다([공지](https://github.com/makenotion/notion-mcp-server#readme), 2026-12-26 확인).

```sh
git clone https://github.com/elfenomenokim/notion-mcp-shared
cd notion-mcp-shared
openssl rand -hex 24 | ./install.sh --secret
./install.sh
```

셋째 줄은 로컬 비밀번호를 만듭니다. 넷째 줄은 공식 서버를 받아 빌드하고 서비스를 켭니다. 끝나면 `Installed notion-mcp-shared at http://127.0.0.1:58983/mcp.`가 나옵니다.

## 처음 쓰기

1. [Notion 개발자 포털](https://app.notion.com/developers/connections)에서 API token 방식의 connection을 만듭니다(workspace owner만 가능). **Configuration** 탭에서 `ntn_`으로 시작하는 토큰을 복사하고, **Content access** 탭에서 AI가 쓸 페이지를 고릅니다. AI는 그 페이지를 고치고 내용을 더할 수도 있습니다. 막으려면 **Configuration** 탭에서 **Update content**와 **Insert content**를 끄세요.

2. 터미널에서 값 두 개를 설정합니다. AI 클라이언트는 이 터미널에서 실행하세요. 이미 켜 둔 클라이언트에는 적용되지 않습니다.

```sh
export NOTION_TOKEN=ntn_여기에_내_토큰
export NOTION_MCP_AUTH_TOKEN="$(sed 's/^NOTION_MCP_AUTH_TOKEN=//' ~/.secrets/notion-mcp-shared.env)"
```

터미널을 새로 열면 다시 설정해야 합니다. 두 줄을 셸 설정 파일에 넣으면 계속 쓸 수 있지만, 토큰이 그 파일에 암호화 없이 남습니다.

3. Claude Code에 서버를 등록합니다. 작은따옴표를 그대로 두세요. 그래야 설정 파일에 값이 아니라 이름이 저장됩니다. 이미 `notion`이라는 서버가 있다면 `claude mcp remove notion`으로 먼저 지웁니다.

```sh
claude mcp add --transport http --scope user notion http://127.0.0.1:58983/mcp \
  --header 'Authorization: Bearer ${NOTION_MCP_AUTH_TOKEN}' \
  --header 'Notion-Token: ${NOTION_TOKEN}'
claude mcp list
```

`notion: http://127.0.0.1:58983/mcp (HTTP) - ✔ Connected`가 보이면 됩니다.

4. 같은 터미널에서 `claude`를 실행하고 "Notion에서 검색해 줘"라고 해 봅니다. `Connected`는 로컬 서비스가 답한다는 뜻일 뿐입니다. 검색 결과가 나와야 토큰과 페이지 접근까지 된 것입니다.

Codex, Pi, Kimi Code, Antigravity는 [클라이언트 설정](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/ko/reference.md#클라이언트-설정)을 보세요. Kimi Code와 Antigravity는 설정 파일에 값을 직접 적어야 합니다.

## 알아 둘 것

- 공식 Notion 서버는 2.7.0 버전을 고정해 씁니다.
- 한 사람이 컴퓨터 한 대에서 쓰는 구성입니다. 같은 컴퓨터(`127.0.0.1`)의 연결만 받고 TLS는 없습니다.
- `./install.sh`를 다시 실행해도 기존 서비스를 바꾸지 않습니다. 업데이트하거나 지우려면 [이 순서](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/docs/ko/reference.md#업데이트와-삭제)를 따르세요.
- 아이콘으로 실행한 데스크톱 앱은 터미널에서 설정한 값을 못 볼 수 있습니다.

[변경 기록](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/CHANGELOG.md) · [기여하기](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/CONTRIBUTING.md) · [보안](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/SECURITY.md) · [문제 알리기](https://github.com/elfenomenokim/notion-mcp-shared/issues/new/choose)

---

메모리를 아꼈다면 [별](https://github.com/elfenomenokim/notion-mcp-shared) 하나가 다른 사람이 찾는 데 도움이 됩니다.

[MIT 라이선스](https://github.com/elfenomenokim/notion-mcp-shared/blob/main/LICENSE). Notion과 관계없는 비공식 커뮤니티 프로젝트입니다.
