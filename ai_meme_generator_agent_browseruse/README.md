# AI Meme Generator Agent - Browser Use

这是一个基于 Streamlit 的 AI meme 生成器示例：用户输入梗图创意，应用调用 Claude、DeepSeek 或 OpenAI 模型，通过 Browser Use 自动操作 ImgFlip 选择模板、填写文案并生成图片。

项目来源参考：Shubhamsaboo/awesome-llm-apps/starter_ai_agents/ai_meme_generator_agent_browseruse。

## 功能

- Streamlit 页面输入 meme prompt，并点击按钮生成梗图。
- 支持 Claude、DeepSeek、OpenAI 三类模型。
- API Key 可写入 `.env`，也可在 Streamlit 侧边栏临时输入。
- 使用 Browser Use 驱动浏览器，在 ImgFlip 上自动搜索模板、添加文字并生成 meme。
- 生成后在页面中展示图片预览，并提供 ImgFlip 图片链接。

## 环境要求

- Python 3.10 或 Python 3.11。
- 可访问模型 API、Playwright 浏览器下载源和 ImgFlip 的网络环境。
- 根据选择的模型准备对应 API Key：
  - `OPENAI_API_KEY`
  - `ANTHROPIC_API_KEY`
  - `DEEPSEEK_API_KEY`

## Windows PowerShell 安装与运行

```powershell
cd ai_meme_generator_agent_browseruse
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install
Copy-Item .env.example .env
.\run.ps1
```

也可以直接用 Streamlit 启动：

```powershell
python -m streamlit run app.py
```

## macOS/Linux 安装与运行

```bash
cd ai_meme_generator_agent_browseruse
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install
cp .env.example .env
chmod +x run.sh
./run.sh
```

## 使用步骤

1. 复制 `.env.example` 为 `.env`。
2. 按需填写 `OPENAI_API_KEY`、`ANTHROPIC_API_KEY` 或 `DEEPSEEK_API_KEY`。
3. 启动 Streamlit 应用。
4. 在侧边栏选择模型；如果没有写入 `.env`，就在侧边栏输入对应 API Key。
5. 在主页面输入 meme 创意，例如 `AI agents debugging their own browser automation`。
6. 点击生成按钮，等待 Browser Use 自动打开 ImgFlip 并生成图片。
7. 查看页面中的图片预览和直接图片链接。

## 常见问题

### Playwright 浏览器缺失

如果终端提示找不到浏览器、浏览器可执行文件缺失，重新运行：

```bash
python -m playwright install
```

### API 调用失败

如果页面提示生成失败，请检查：

- 当前选择的模型是否对应正确的 API Key。
- `.env` 中的键名是否为 `OPENAI_API_KEY`、`ANTHROPIC_API_KEY` 或 `DEEPSEEK_API_KEY`。
- API Key 是否有效、账户是否有余额或模型访问权限。
- 当前网络是否能访问对应模型服务。

### 没有返回图片 URL

如果 Browser Use 完成操作但页面提示没有找到 ImgFlip 图片链接，可以尝试：

- 换一个更清晰、包含动作或场景的 prompt。
- 重新生成一次，ImgFlip 页面状态偶尔会影响自动化流程。
- 查看终端日志，确认 Browser Use 是否成功点击了 Generate meme 并复制到结果链接。

## 安全提示

不要提交 `.env` 文件。它通常包含私密 API Key，应只保存在本地环境中。

Meme prompts and generated content may be sent to external model providers, ImgFlip, and browser automation services. Avoid including secrets, private data, or sensitive content in prompts.
