# AI Meme Generator Agent BrowserUse 工程化复现设计

## 背景

目标是在 `Ting-yun-86/Codex_clone` 仓库中新增一个独立子项目：`ai_meme_generator_agent_browseruse/`。该子项目复现 `Shubhamsaboo/awesome-llm-apps` 中的 `starter_ai_agents/ai_meme_generator_agent_browseruse` 示例，并进行轻量工程化整理，使其更适合作为个人 GitHub 仓库中的可运行项目。

第一版重点是本地可运行、结构清晰、说明完整、避免提交密钥。增强范围围绕工程化体验展开，不扩展为大型应用。

## 目标

- 在 `Codex_clone` 仓库下创建 `ai_meme_generator_agent_browseruse/` 子目录。
- 保留原项目核心功能：通过 Streamlit 页面输入 meme 想法，选择 Claude、DeepSeek 或 OpenAI 模型，使用 `browser-use` 和 Playwright 自动访问 ImgFlip 生成 meme。
- 增加清晰的本地运行文档，尤其覆盖 Windows / PowerShell 场景。
- 使用 `.env.example` 说明 API key 配置方式，确保真实密钥不会被提交。
- 提供简洁启动脚本，降低本地启动成本。
- 整理 Python 代码，去除未使用 import，增强错误提示和模型配置逻辑。

## 非目标

- 不在第一版加入 Docker。
- 不加入数据库、用户系统、生成历史记录或云部署。
- 不重写为完整 Python package 或 CLI 工具。
- 不改变核心生成流程为非 ImgFlip 方案。
- 不提交任何真实 API key。

## 目录结构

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

## 组件设计

### `app.py`

`app.py` 是 Streamlit 应用入口。它包含三个主要职责：

1. 渲染用户界面：模型选择、API key 输入、meme 想法输入、生成按钮、结果展示。
2. 初始化对应模型：Claude 使用 `ChatAnthropic`，DeepSeek 和 OpenAI 使用 `ChatOpenAI`，DeepSeek 设置 `base_url`。
3. 调用 `browser-use` 的 `Agent` 执行 ImgFlip 自动化任务，并从最终结果中提取图片 URL。

代码会保留原项目的 browser automation prompt，但会做轻量整理，让模型配置、异常处理和 URL 提取更清楚。

### `requirements.txt`

依赖以原项目为基础，覆盖：

- `streamlit`
- `browser-use`
- `playwright`
- `langchain-openai`
- `langchain-anthropic`
- `python-dotenv`

版本策略优先选择与原项目兼容的固定或半固定版本，避免用户安装时拉到不兼容的大版本。

### `.env.example`

提供占位配置：

```env
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
DEEPSEEK_API_KEY=
```

应用仍允许用户在 Streamlit 页面输入 key；后续实现中可同时支持从环境变量读取默认值，提升本地体验。

### 启动脚本

`run.ps1` 面向 Windows / PowerShell，`run.sh` 面向 macOS / Linux。脚本目标是启动 Streamlit 应用，不承担复杂安装职责。依赖安装和 Playwright 浏览器安装仍在 README 中明确说明。

## 数据流

1. 用户打开 Streamlit 页面。
2. 用户选择模型并提供对应 API key，或由环境变量提供默认 key。
3. 用户输入 meme idea。
4. 应用构造 browser-use 任务描述。
5. browser-use 调用所选 LLM，控制浏览器访问 ImgFlip、选择模板、填写文字并生成 meme。
6. 应用从 agent final result 中提取 ImgFlip URL，并转换为直接图片 URL。
7. Streamlit 显示图片预览和链接。

## 错误处理

- 未输入 API key：提示用户提供所选模型的 key。
- 未输入 meme idea：提示用户输入内容。
- 模型调用失败：显示异常摘要，并提示检查 key、额度、模型权限。
- Playwright 或浏览器缺失：README 中提供 `python -m playwright install` 指令；应用错误中保留原始异常信息方便排查。
- URL 提取失败：提示生成失败或结果格式异常，建议换一个 prompt 重试。

## 本地运行体验

README 将包含以下步骤：

1. 进入子目录。
2. 创建并激活虚拟环境。
3. 安装 Python 依赖。
4. 安装 Playwright 浏览器。
5. 复制 `.env.example` 为 `.env` 并填入需要的 key，或在页面手动输入。
6. 使用 `streamlit run app.py`、`run.ps1` 或 `run.sh` 启动应用。

## GitHub 提交策略

实现会直接提交到 `Ting-yun-86/Codex_clone` 的 `main` 分支，在 `ai_meme_generator_agent_browseruse/` 下新增项目文件。不会修改仓库中无关文件。

## 验证计划

- 检查 Python 文件语法：`python -m py_compile app.py`。
- 检查依赖文件和 README 是否存在且路径正确。
- 如环境允许，启动 Streamlit：`streamlit run app.py`。
- 不会在没有用户 API key 的情况下执行真实 meme 生成调用。

## 待实现清单

- 创建子项目目录和文件。
- 整理 `app.py`。
- 编写中文 README。
- 添加 `.env.example`、`.gitignore` 和启动脚本。
- 提交到 GitHub 仓库。
- 尝试本地语法级验证；如果缺依赖或网络受限，在结果中明确说明。
