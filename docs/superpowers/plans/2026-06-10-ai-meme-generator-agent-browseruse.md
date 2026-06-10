# AI Meme Generator Agent BrowserUse Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a clean, local-first Streamlit subproject in `ai_meme_generator_agent_browseruse/` that reproduces the BrowserUse AI meme generator and is ready to run locally and live inside `Ting-yun-86/Codex_clone`.

**Architecture:** Keep the project as one focused Streamlit app plus local setup files. `app.py` owns UI rendering, model initialization, browser-use task execution, and result URL extraction; README and scripts make setup predictable without adding Docker or package scaffolding.

**Tech Stack:** Python, Streamlit, browser-use, Playwright, LangChain OpenAI, LangChain Anthropic, python-dotenv, GitHub repository contents API or git push.

---

## File Structure

Create these files under the repository root:

```text
ai_meme_generator_agent_browseruse/
  README.md
  requirements.txt
  .env.example
  .gitignore
  run.ps1
  run.sh
  app.py
```

Responsibilities:

- `ai_meme_generator_agent_browseruse/app.py`: Streamlit application, environment loading, model factory, browser-use agent task, ImgFlip URL parsing, and user-facing errors.
- `ai_meme_generator_agent_browseruse/requirements.txt`: Python dependency pins compatible with the source project.
- `ai_meme_generator_agent_browseruse/.env.example`: Safe API key template.
- `ai_meme_generator_agent_browseruse/.gitignore`: Prevent local secrets, virtual environments, caches, and Streamlit local state from being committed.
- `ai_meme_generator_agent_browseruse/run.ps1`: Windows PowerShell Streamlit launcher.
- `ai_meme_generator_agent_browseruse/run.sh`: macOS/Linux Streamlit launcher.
- `ai_meme_generator_agent_browseruse/README.md`: Chinese-first setup and troubleshooting guide.

## Implementation Tasks

### Task 1: Create Project Skeleton and Secret-Safe Config

**Files:**
- Create: `ai_meme_generator_agent_browseruse/.env.example`
- Create: `ai_meme_generator_agent_browseruse/.gitignore`
- Create: `ai_meme_generator_agent_browseruse/requirements.txt`

- [ ] **Step 1: Create `.env.example`**

Create `ai_meme_generator_agent_browseruse/.env.example` with exactly:

```env
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
DEEPSEEK_API_KEY=
```

- [ ] **Step 2: Create `.gitignore`**

Create `ai_meme_generator_agent_browseruse/.gitignore` with exactly:

```gitignore
# Local secrets
.env
.env.*
!.env.example

# Python
__pycache__/
*.py[cod]
*.pyo
.pytest_cache/
.mypy_cache/
.ruff_cache/

# Virtual environments
.venv/
venv/
env/

# Streamlit
.streamlit/secrets.toml

# OS and editor files
.DS_Store
Thumbs.db
.vscode/
.idea/
```

- [ ] **Step 3: Create `requirements.txt`**

Create `ai_meme_generator_agent_browseruse/requirements.txt` with exactly:

```text
streamlit>=1.41,<2
browser-use==0.1.26
playwright==1.49.1
langchain-openai>=0.2,<0.3
langchain-anthropic>=0.3,<0.4
python-dotenv>=1.0,<2
```

- [ ] **Step 4: Verify file presence**

Run from repository root:

```bash
ls ai_meme_generator_agent_browseruse
```

Expected: output includes `.env.example`, `.gitignore`, and `requirements.txt`.

- [ ] **Step 5: Commit skeleton files**

```bash
git add ai_meme_generator_agent_browseruse/.env.example ai_meme_generator_agent_browseruse/.gitignore ai_meme_generator_agent_browseruse/requirements.txt
git commit -m "chore: add meme generator project skeleton"
```

Expected: commit succeeds and no `.env` file is staged.

### Task 2: Implement the Streamlit Application

**Files:**
- Create: `ai_meme_generator_agent_browseruse/app.py`

- [ ] **Step 1: Create `app.py` with model setup and URL parsing**

Create `ai_meme_generator_agent_browseruse/app.py` with exactly:

```python
import asyncio
import os
import re
from typing import Optional

import streamlit as st
from browser_use import Agent
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI

load_dotenv()

MODEL_CONFIG = {
    "Claude": {
        "env_var": "ANTHROPIC_API_KEY",
        "help": "Get your API key from https://console.anthropic.com",
    },
    "DeepSeek": {
        "env_var": "DEEPSEEK_API_KEY",
        "help": "Get your API key from https://platform.deepseek.com",
    },
    "OpenAI": {
        "env_var": "OPENAI_API_KEY",
        "help": "Get your API key from https://platform.openai.com",
    },
}


def build_llm(model_choice: str, api_key: str):
    if model_choice == "Claude":
        return ChatAnthropic(
            model="claude-3-5-sonnet-20241022",
            api_key=api_key,
        )

    if model_choice == "DeepSeek":
        return ChatOpenAI(
            base_url="https://api.deepseek.com/v1",
            model="deepseek-chat",
            api_key=api_key,
            temperature=0.3,
        )

    return ChatOpenAI(
        model="gpt-4o",
        api_key=api_key,
        temperature=0.0,
    )


def extract_imgflip_image_url(agent_result: Optional[str]) -> Optional[str]:
    if not agent_result:
        return None

    direct_match = re.search(r"https://i\.imgflip\.com/([A-Za-z0-9]+)\.(?:jpg|jpeg|png)", agent_result)
    if direct_match:
        meme_id = direct_match.group(1)
        return f"https://i.imgflip.com/{meme_id}.jpg"

    page_match = re.search(r"https://imgflip\.com/i/([A-Za-z0-9]+)", agent_result)
    if page_match:
        meme_id = page_match.group(1)
        return f"https://i.imgflip.com/{meme_id}.jpg"

    return None


def build_task_description(query: str) -> str:
    return (
        "You are a meme generator expert. You are given a query and you need to generate a meme for it.\n"
        "1. Go to https://imgflip.com/memetemplates \n"
        "2. Click on the Search bar in the middle and search for ONLY ONE MAIN ACTION VERB "
        f"(like 'bully', 'laugh', 'cry') in this query: '{query}'\n"
        f"3. Choose any meme template that metaphorically fits the meme topic: '{query}'\n"
        "   by clicking on the 'Add Caption' button below it\n"
        f"4. Write a Top Text (setup/context) and Bottom Text (punchline/outcome) related to '{query}'.\n"
        "5. Check the preview making sure it is funny and a meaningful meme. Adjust text directly if needed. \n"
        "6. Look at the meme and text on it, if it does not make sense, retry with different text. \n"
        "7. Click on the Generate meme button to generate the meme\n"
        "8. Copy the image link and give it as the output\n"
    )


async def generate_meme(query: str, model_choice: str, api_key: str) -> Optional[str]:
    llm = build_llm(model_choice, api_key)
    agent = Agent(
        task=build_task_description(query),
        llm=llm,
        max_actions_per_step=5,
        max_failures=25,
        use_vision=(model_choice != "DeepSeek"),
    )

    history = await agent.run()
    return extract_imgflip_image_url(history.final_result())


def get_default_api_key(model_choice: str) -> str:
    env_var = MODEL_CONFIG[model_choice]["env_var"]
    return os.getenv(env_var, "")


def render_sidebar() -> tuple[str, str]:
    with st.sidebar:
        st.header("Model Configuration")
        model_choice = st.selectbox(
            "Select AI Model",
            ["Claude", "DeepSeek", "OpenAI"],
            index=0,
            help="Choose which LLM to use for meme generation.",
        )

        default_key = get_default_api_key(model_choice)
        api_key = st.text_input(
            f"{model_choice} API Key",
            value=default_key,
            type="password",
            help=MODEL_CONFIG[model_choice]["help"],
        )

    return model_choice, api_key


def main() -> None:
    st.set_page_config(
        page_title="AI Meme Generator Agent",
        page_icon="🎭",
        layout="centered",
    )

    st.title("AI Meme Generator Agent - Browser Use")
    st.info(
        "This app uses an AI browser agent to generate memes on ImgFlip. "
        "Provide an API key, describe the meme idea, and let the browser automation do the rest."
    )

    model_choice, api_key = render_sidebar()

    st.subheader("Describe Your Meme Concept")
    query = st.text_input(
        "Meme Idea Input",
        placeholder="Example: AI agents debugging their own browser automation",
        label_visibility="collapsed",
    )

    if st.button("Generate Meme", type="primary"):
        if not api_key:
            st.warning(f"Please provide the {model_choice} API key.")
            st.stop()

        if not query:
            st.warning("Please enter a meme idea.")
            st.stop()

        with st.spinner(f"{model_choice} is generating your meme..."):
            try:
                meme_url = asyncio.run(generate_meme(query, model_choice, api_key))
            except Exception as exc:
                st.error(f"Generation failed: {exc}")
                st.info(
                    "Check that your API key is valid, your account has model access, "
                    "and Playwright browsers are installed with `python -m playwright install`."
                )
                st.stop()

        if meme_url:
            st.success("Meme generated successfully.")
            st.image(meme_url, caption="Generated Meme Preview", use_container_width=True)
            st.markdown(f"**Direct image URL:** [{meme_url}]({meme_url})")
        else:
            st.error("The agent finished, but no ImgFlip image URL was found. Try a different prompt.")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run syntax check**

Run from repository root:

```bash
python -m py_compile ai_meme_generator_agent_browseruse/app.py
```

Expected: command exits with status 0 and prints no syntax errors.

- [ ] **Step 3: Commit application file**

```bash
git add ai_meme_generator_agent_browseruse/app.py
git commit -m "feat: add browser-use meme generator app"
```

Expected: commit succeeds.

### Task 3: Add Cross-Platform Launch Scripts

**Files:**
- Create: `ai_meme_generator_agent_browseruse/run.ps1`
- Create: `ai_meme_generator_agent_browseruse/run.sh`

- [ ] **Step 1: Create PowerShell launcher**

Create `ai_meme_generator_agent_browseruse/run.ps1` with exactly:

```powershell
$ErrorActionPreference = "Stop"

Set-Location -Path $PSScriptRoot
python -m streamlit run app.py
```

- [ ] **Step 2: Create shell launcher**

Create `ai_meme_generator_agent_browseruse/run.sh` with exactly:

```bash
#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
python -m streamlit run app.py
```

- [ ] **Step 3: Mark shell launcher executable on Unix-like systems**

Run from repository root:

```bash
chmod +x ai_meme_generator_agent_browseruse/run.sh
```

Expected: command succeeds on macOS/Linux. On Windows PowerShell, skip this command and rely on GitHub storing the script content.

- [ ] **Step 4: Commit launch scripts**

```bash
git add ai_meme_generator_agent_browseruse/run.ps1 ai_meme_generator_agent_browseruse/run.sh
git commit -m "chore: add meme generator launch scripts"
```

Expected: commit succeeds.

### Task 4: Write Chinese-First README

**Files:**
- Create: `ai_meme_generator_agent_browseruse/README.md`

- [ ] **Step 1: Create README**

Create `ai_meme_generator_agent_browseruse/README.md` with exactly:

```markdown
# AI Meme Generator Agent - Browser Use

这是一个本地可运行的 AI meme 生成器复现项目。应用使用 Streamlit 提供网页界面，通过 `browser-use` 和 Playwright 控制浏览器访问 ImgFlip，并调用 Claude、DeepSeek 或 OpenAI 模型完成模板选择、文案填写和图片链接提取。

项目来源参考：`Shubhamsaboo/awesome-llm-apps/starter_ai_agents/ai_meme_generator_agent_browseruse`。

## 功能

- 通过 Streamlit 输入 meme 想法。
- 支持 Claude、DeepSeek、OpenAI 三种模型入口。
- 支持从 `.env` 读取 API key，也支持在页面侧边栏手动输入。
- 使用 Browser Use 自动操作 ImgFlip 生成 meme。
- 在页面中显示生成后的图片预览和直链。

## 环境要求

- Python 3.10 或 3.11
- 可访问模型 API 和 ImgFlip 的网络环境
- 至少一个可用 API key：
  - OpenAI: `OPENAI_API_KEY`
  - Anthropic Claude: `ANTHROPIC_API_KEY`
  - DeepSeek: `DEEPSEEK_API_KEY`

## Windows 本地运行

在 PowerShell 中执行：

```powershell
cd ai_meme_generator_agent_browseruse
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install
Copy-Item .env.example .env
```

打开 `.env`，填入你要使用的模型 API key。也可以不填 `.env`，启动后在网页侧边栏手动输入 key。

启动应用：

```powershell
.\run.ps1
```

或者：

```powershell
python -m streamlit run app.py
```

## macOS / Linux 本地运行

```bash
cd ai_meme_generator_agent_browseruse
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install
cp .env.example .env
./run.sh
```

## 使用方式

1. 打开 Streamlit 输出的本地地址，通常是 `http://localhost:8501`。
2. 在侧边栏选择模型。
3. 输入对应 API key，或提前在 `.env` 中配置。
4. 在主页面输入 meme 想法。
5. 点击 `Generate Meme`。
6. 等待浏览器自动化完成后查看图片预览和链接。

## 常见问题

### 缺少 Playwright 浏览器

如果看到浏览器缺失、Chromium 不存在或 Playwright 相关错误，执行：

```bash
python -m playwright install
```

### API 调用失败

请检查：

- API key 是否正确。
- 账户是否有对应模型权限。
- 账户余额或额度是否足够。
- 当前网络是否能访问模型服务。

### 没有生成图片链接

Browser Use 会真实操作网页，ImgFlip 页面变化、网络延迟或模型输出不稳定都可能导致失败。可以换一个更明确的 meme 想法重试。

## 安全说明

不要提交 `.env` 文件。仓库只保留 `.env.example`，真实 API key 应保存在本地环境变量或本地 `.env` 文件中。
```

- [ ] **Step 2: Verify README mentions every required run step**

Run from repository root:

```bash
grep -E "python -m playwright install|python -m streamlit run app.py|OPENAI_API_KEY|ANTHROPIC_API_KEY|DEEPSEEK_API_KEY" ai_meme_generator_agent_browseruse/README.md
```

Expected: output includes all five searched strings.

- [ ] **Step 3: Commit README**

```bash
git add ai_meme_generator_agent_browseruse/README.md
git commit -m "docs: add meme generator setup guide"
```

Expected: commit succeeds.

### Task 5: Final Verification and Push

**Files:**
- Verify: `ai_meme_generator_agent_browseruse/app.py`
- Verify: `ai_meme_generator_agent_browseruse/README.md`
- Verify: `ai_meme_generator_agent_browseruse/requirements.txt`
- Verify: `ai_meme_generator_agent_browseruse/.env.example`
- Verify: `ai_meme_generator_agent_browseruse/.gitignore`
- Verify: `ai_meme_generator_agent_browseruse/run.ps1`
- Verify: `ai_meme_generator_agent_browseruse/run.sh`

- [ ] **Step 1: Run Python syntax verification**

```bash
python -m py_compile ai_meme_generator_agent_browseruse/app.py
```

Expected: command exits with status 0.

- [ ] **Step 2: Check no local secret file is staged**

```bash
git status --short
```

Expected: no `.env` file appears in output.

- [ ] **Step 3: Optionally start Streamlit without generating a meme**

```bash
cd ai_meme_generator_agent_browseruse
python -m streamlit run app.py
```

Expected: Streamlit starts and prints a local URL. Do not click `Generate Meme` unless a real API key is intentionally provided.

- [ ] **Step 4: Push commits to GitHub**

```bash
git push origin main
```

Expected: push succeeds to `Ting-yun-86/Codex_clone`.

- [ ] **Step 5: Confirm remote file tree**

Open or fetch:

```text
https://github.com/Ting-yun-86/Codex_clone/tree/main/ai_meme_generator_agent_browseruse
```

Expected: the directory contains `README.md`, `requirements.txt`, `.env.example`, `.gitignore`, `run.ps1`, `run.sh`, and `app.py`.

## Self-Review

Spec coverage:

- New subdirectory: Task 1 creates the directory through its first files.
- Core Streamlit app: Task 2 implements `app.py`.
- Environment example and secret safety: Task 1 creates `.env.example` and `.gitignore`.
- Launch scripts: Task 3 creates `run.ps1` and `run.sh`.
- Chinese setup documentation: Task 4 creates README.
- Verification: Task 5 runs syntax checks and remote tree confirmation.
- No Docker, database, package restructure, or history feature is introduced.

Placeholder scan:

- The plan contains no `TBD`, `TODO`, or deferred implementation instructions.
- Code-bearing steps include exact file contents.
- Commands include expected outcomes.

Type and naming consistency:

- Model name is consistently `DeepSeek` in UI and code.
- Environment variable names match `.env.example`, README, and `MODEL_CONFIG`.
- App entry path is consistently `ai_meme_generator_agent_browseruse/app.py`.
