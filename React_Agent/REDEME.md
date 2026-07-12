**DeepSeek ReAct Agent 实践手册**

基于 Python、LangChain、LangGraph 与 DeepSeek API

适用平台：Windows / macOS / Linux

版本：2026-07

# 1. 实践目标

本手册帮助你完成：

- 在 `React_Agent` 目录中创建并激活 Python 虚拟环境。
- 配置 DeepSeek API Key 并从 `.env` 读取。
- 使用 `langchain_deepseek` 构建简单的 ReAct Agent。
- 运行 `react_agent_basic.py` 并排查常见错误。

# 2. 当前实际项目结构

React_Agent/
├── .env
├── .gitignore
├── DeepSeek_ReAct_Agent_实践手册.md
├── react_agent_basic.py
├── requirements.txt
└── venv/

> 当前仓库实际根目录是 `React_Agent`，不是文档中原来的 `Langgraph` 示例。

# 3. 准备工作

- Python 3.10 或更高版本。
- 可正常访问 DeepSeek API。
- 一个 DeepSeek 开放平台账户和可用 API Key。
- 推荐编辑器：Visual Studio Code。

# 4. 检查 Python

## 4.1 Windows PowerShell

py --version
# 如果 py 不可用，再尝试
python --version

## 4.2 macOS / Linux

python3 --version

# 5. 进入项目目录并创建虚拟环境

## Windows PowerShell

cd C:\Users\JSJN\Desktop\SSPU_Summer_camp\React_Agent
py -m venv venv

## macOS / Linux

cd ~/Desktop/SSPU_Summer_camp/React_Agent
python3 -m venv venv

# 6. 激活虚拟环境

## 6.1 Windows PowerShell

.\venv\Scripts\Activate.ps1

如果出现脚本执行策略限制：

Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
.\venv\Scripts\Activate.ps1

## 6.2 Windows CMD

venv\Scripts\activate.bat

## 6.3 macOS / Linux

source venv/bin/activate

激活成功后，终端前面通常会出现 `(venv)`。

退出虚拟环境：

deactivate

# 7. 安装依赖

已激活虚拟环境后执行：

python -m pip install --upgrade pip
pip install -U langchain langgraph langchain-deepseek python-dotenv

将当前依赖写入：

pip freeze > requirements.txt

以后重新安装：

pip install -r requirements.txt

> 注意：安装包名是 `langchain-deepseek`；Python 导入名是 `langchain_deepseek`。

# 8. 配置 DeepSeek API Key

在 `React_Agent` 根目录创建 `.env`：

DEEPSEEK_API_KEY=你的真实API_Key

不要将 `.env` 上传到 GitHub，也不要在公开场合泄露 API Key。

# 9. 创建 `.gitignore`

.env
venv/
.venv/
__pycache__/
*.pyc

# 10. 确认 `.env` 路径正确

当前项目根目录下，`react_agent_basic.py` 与 `.env` 在同一目录。
脚本中应使用：

```python
PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")
```

如果使用 `parent.parent`，脚本会去 `SSPU_Summer_camp` 目录查找 `.env`，导致读取失败。

# 11. 运行 ReAct Agent

## Windows PowerShell

cd C:\Users\JSJN\Desktop\SSPU_Summer_camp\React_Agent
.\venv\Scripts\Activate.ps1
python .\react_agent_basic.py

## macOS / Linux

cd ~/Desktop/SSPU_Summer_camp/React_Agent
source venv/bin/activate
python react_agent_basic.py

# 12. 脚本核心说明

`react_agent_basic.py` 的关键逻辑：

- 加载 `.env` 中的 `DEEPSEEK_API_KEY`
- 初始化 `ChatDeepSeek`
- 定义一个安全的 `calculator` 工具
- 用 `create_agent(...)` 创建 ReAct Agent
- 通过循环与用户交互

# 13. 常见问题

## 13.1 没有读取到 DEEPSEEK_API_KEY

原因：`.env` 文件位置错误或变量名拼写错误。

解决：

- 确认 `.env` 在 `React_Agent` 根目录。
- 确认 `.env` 内容为 `DEEPSEEK_API_KEY=你的真实API_Key`。
- 确认脚本使用 `Path(__file__).resolve().parent` 加载 `.env`。

## 13.2 ModuleNotFoundError: dotenv

原因：未安装 `python-dotenv`。

解决：

- `pip install python-dotenv`

## 13.3 401 Unauthorized

原因：API Key 无效或复制不完整。

解决：

- 重新生成 API Key
- 更新 `.env` 中的值

## 13.4 429 Too Many Requests

原因：请求频率或配额超限。

解决：

- 等待几分钟再试
- 降低请求频率

## 13.5 访问 GitHub 失败

原因：网络、代理或 TLS 问题。

解决：

- 确认网络可访问 `https://github.com`
- 检查本机代理设置
- 复现时报错时记录完整错误信息

# 14. 推荐扩展

- 增加当前时间工具
- 增加本地文本文件读取工具
- 增加网页搜索工具
- 为 Agent 添加多轮会话记忆
- 加入日志、异常处理、调用成本统计

# 15. 参考链接

- DeepSeek API 文档：https://api-docs.deepseek.com/
- DeepSeek API Key：https://platform.deepseek.com/api_keys
- LangChain DeepSeek 集成：https://docs.langchain.com/oss/python/integrations/chat/deepseek
