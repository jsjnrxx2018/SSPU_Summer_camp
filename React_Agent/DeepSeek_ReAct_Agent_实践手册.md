**DeepSeek ReAct Agent  
实践手册**

基于 Python、LangChain、LangGraph 与 DeepSeek API

适用平台：Windows / macOS / Linux  
面向初学者的逐步操作指南

版本：2026-07

# 1. 实践目标

完成本手册后，你将能够：

- 创建并激活 Python 虚拟环境。

- 配置 DeepSeek API Key。

- 使用 LangChain 的 DeepSeek 专用集成调用模型。

- 创建一个带计算工具的 ReAct Agent。

- 运行、观察并排查常见错误。

# 2. 最终项目结构

Langgraph/  
├── .env  
├── .gitignore  
├── requirements.txt  
├── venv/ \# Windows 可用此名称  
├── .venv/ \# macOS/Linux 常用此名称  
└── 1_Introduction/  
└── react_agent_basic.py

**注意：**虚拟环境目录名称可以是 venv 或
.venv，二选一即可。下面示例统一使用 venv。

# 3. 准备工作

- Python 3.10 或更高版本。

- 可正常访问 DeepSeek API。

- 一个 DeepSeek 开放平台账户和可用 API Key。

- 推荐编辑器：Visual Studio Code。

# 4. 检查 Python

## 4.1 Windows PowerShell

py --version  
\# 如果 py 不可用，再尝试  
python --version

## 4.2 macOS / Linux

python3 --version

**注意：**如果命令无法识别，请先安装 Python。Windows 安装时建议勾选“Add
python.exe to PATH”。

# 5. 创建项目与虚拟环境

## 5.1 Windows PowerShell

cd C:\Users\JSJN\Desktop  
mkdir Langgraph  
cd Langgraph  
py -m venv venv

## 5.2 macOS / Linux

cd ~/Desktop  
mkdir -p Langgraph  
cd Langgraph  
python3 -m venv venv

# 6. 激活虚拟环境

## 6.1 Windows PowerShell

.\venv\Scripts\Activate.ps1

如果提示禁止运行脚本：

Set-ExecutionPolicy -Scope CurrentUser RemoteSigned  
.\venv\Scripts\Activate.ps1

**注意：**出现确认提示时，单独输入 Y 后按回车，不要写成 RemoteSignedY。

## 6.2 Windows CMD

venv\Scripts\activate.bat

## 6.3 macOS / Linux

source venv/bin/activate

激活成功后，终端前面通常会出现：

(venv)

退出虚拟环境：

deactivate

# 7. 安装依赖

以下命令在 Windows、macOS 和 Linux
中基本相同，只要虚拟环境已经激活即可。

python -m pip install --upgrade pip  
pip install -U langchain langgraph langchain-deepseek python-dotenv

保存依赖清单：

pip freeze \> requirements.txt

以后重新安装：

pip install -r requirements.txt

**注意：**安装包名是 langchain-deepseek；Python 导入名是
langchain_deepseek。

# 8. 获取并配置 DeepSeek API Key

1.  登录 DeepSeek 开放平台。

2.  进入 API Keys 页面。

3.  创建新的 API Key，并立即复制保存。

4.  确认账户具有可用余额或配额。

## 8.1 创建 .env 文件

在 Langgraph 项目根目录创建名为 .env 的文件，内容如下：

DEEPSEEK_API_KEY=你的真实API_Key

**注意：**不要把 API Key 上传到
GitHub，也不要在截图、聊天记录或公开代码中暴露。

## 8.2 创建 .gitignore

.env  
venv/  
.venv/  
\_\_pycache\_\_/  
\*.pyc

# 9. 第一次测试 DeepSeek 模型

创建目录和测试文件。

## 9.1 Windows PowerShell

mkdir 1_Introduction  
New-Item .\1_Introduction\test_deepseek.py -ItemType File

## 9.2 macOS / Linux

mkdir -p 1_Introduction  
touch 1_Introduction/test_deepseek.py

将下面代码写入 test_deepseek.py：

import os  
from pathlib import Path  
  
from dotenv import load_dotenv  
from langchain_deepseek import ChatDeepSeek  
  
\# 明确加载项目根目录中的 .env  
PROJECT_ROOT = Path(\_\_file\_\_).resolve().parent.parent  
load_dotenv(PROJECT_ROOT / ".env")  
  
api_key = os.getenv("DEEPSEEK_API_KEY")  
if not api_key:  
raise RuntimeError("没有读取到 DEEPSEEK_API_KEY，请检查 .env 文件。")  
  
llm = ChatDeepSeek(  
model="deepseek-v4-flash",  
temperature=0,  
max_retries=2,  
)  
  
response = llm.invoke("请用一句话解释什么是 ReAct Agent。")  
print(response.content)

运行：

### Windows

python .\1_Introduction\test_deepseek.py

### macOS / Linux

python 1_Introduction/test_deepseek.py

# 10. 创建 ReAct Agent

ReAct Agent 会根据任务循环执行“判断是否需要工具 → 调用工具 →
读取工具结果 → 生成最终回答”。

创建文件 react_agent_basic.py，并写入以下完整代码：

import ast  
import operator  
import os  
from pathlib import Path  
  
from dotenv import load_dotenv  
from langchain.agents import create_agent  
from langchain_core.tools import tool  
from langchain_deepseek import ChatDeepSeek  
  
PROJECT_ROOT = Path(\_\_file\_\_).resolve().parent.parent  
load_dotenv(PROJECT_ROOT / ".env")  
  
api_key = os.getenv("DEEPSEEK_API_KEY")  
if not api_key:  
raise RuntimeError("没有读取到 DEEPSEEK_API_KEY，请检查 .env 文件。")  
  
\# 只允许基本数学运算，避免直接使用 eval。  
\_OPERATORS = {  
ast.Add: operator.add,  
ast.Sub: operator.sub,  
ast.Mult: operator.mul,  
ast.Div: operator.truediv,  
ast.FloorDiv: operator.floordiv,  
ast.Mod: operator.mod,  
ast.Pow: operator.pow,  
ast.USub: operator.neg,  
ast.UAdd: operator.pos,  
}  
  
def \_calculate(node):  
if isinstance(node, ast.Expression):  
return \_calculate(node.body)  
if isinstance(node, ast.Constant) and isinstance(node.value, (int,
float)):  
return node.value  
if isinstance(node, ast.BinOp) and type(node.op) in \_OPERATORS:  
return \_OPERATORS\[type(node.op)\](\_calculate(node.left),
\_calculate(node.right))  
if isinstance(node, ast.UnaryOp) and type(node.op) in \_OPERATORS:  
return \_OPERATORS\[type(node.op)\](\_calculate(node.operand))  
raise ValueError("表达式包含不支持的内容。")  
  
@tool  
def calculator(expression: str) -\> str:  
"""计算只包含数字、括号和基本运算符的数学表达式。"""  
try:  
tree = ast.parse(expression, mode="eval")  
return str(\_calculate(tree))  
except Exception as exc:  
return f"计算失败：{exc}"  
  
llm = ChatDeepSeek(  
model="deepseek-v4-flash",  
temperature=0,  
max_retries=2,  
)  
  
agent = create_agent(  
model=llm,  
tools=\[calculator\],  
system_prompt=(  
"你是一个严谨的 ReAct Agent。"  
"遇到数学计算必须调用 calculator 工具，"  
"不要依靠心算猜测结果。"  
),  
)  
  
result = agent.invoke(  
{  
"messages": \[  
{  
"role": "user",  
"content": "请计算 123 \* 456 + 78，并解释结果。",  
}  
\]  
}  
)  
  
print(result\["messages"\]\[-1\].content)

# 11. 运行 ReAct Agent

## 11.1 Windows PowerShell

cd C:\Users\JSJN\Desktop\Langgraph  
.\venv\Scripts\Activate.ps1  
python .\1_Introduction\react_agent_basic.py

## 11.2 macOS / Linux

cd ~/Desktop/Langgraph  
source venv/bin/activate  
python 1_Introduction/react_agent_basic.py

预期行为：模型识别到计算任务后调用
calculator，然后根据工具结果生成解释。

# 12. 查看 Agent 的完整执行过程

将脚本最后的输出部分改为：

for message in result\["messages"\]:  
print("-" \* 60)  
print(type(message).\_\_name\_\_)  
print(message)

这样可以看到用户消息、模型工具调用、工具返回结果以及最终回答。

# 13. 改成交互式 Agent

把固定问题替换成以下循环：

while True:  
user_input = input("你：").strip()  
if user_input.lower() in {"exit", "quit", "退出"}:  
break  
  
result = agent.invoke(  
{"messages": \[{"role": "user", "content": user_input}\]}  
)  
print("Agent：", result\["messages"\]\[-1\].content)

**注意：**这个简单循环每次调用都是独立会话。需要连续记忆时，应保存并传入历史
messages，或使用 LangGraph checkpointer。

# 14. 常见报错与解决方法

| 报错或现象                     | 原因                                      | 解决方法                                                         |
|--------------------------------|-------------------------------------------|------------------------------------------------------------------|
| python3 无法识别               | Windows 通常不使用 python3 命令           | 使用 py -m venv venv 或 python -m venv venv                      |
| source 无法识别                | 在 Windows PowerShell 中使用了 Linux 命令 | 使用 .\venv\Scripts\Activate.ps1                                 |
| 禁止运行 Activate.ps1          | PowerShell 执行策略限制                   | 执行 Set-ExecutionPolicy -Scope CurrentUser RemoteSigned         |
| No matching distribution found | 包名拼写错误                              | 使用 langchain-community，而不是 langchian_community             |
| ModuleNotFoundError: dotenv    | 未安装 python-dotenv                      | 执行 pip install python-dotenv                                   |
| 没有读取到 DEEPSEEK_API_KEY    | .env 路径或变量名错误                     | 确认 .env 在项目根目录，变量名完全一致                           |
| 401 Unauthorized               | API Key 无效或复制不完整                  | 重新创建 Key，并替换 .env 中的值                                 |
| 402 / insufficient balance     | 账户余额不足                              | 在 DeepSeek 平台充值或检查余额                                   |
| 429 Too Many Requests          | 请求频率或配额超限                        | 降低请求频率，稍后重试并检查限额                                 |
| 模型不调用工具                 | 模型、工具描述或提示词不合适              | 使用支持工具调用的模型，写清楚工具用途，并设置明确 system_prompt |

# 15. 环境检查命令

## Windows PowerShell

\$env:VIRTUAL_ENV  
python -c "import sys; print(sys.executable)"  
pip list  
Get-Content .env

## macOS / Linux

echo \$VIRTUAL_ENV  
python -c "import sys; print(sys.executable)"  
pip list  
cat .env

**注意：**执行 Get-Content .env 或 cat .env 会显示 API
Key，不要在直播、录屏或公开截图时运行。

# 16. 推荐的下一步实践

- 增加当前时间工具。

- 增加本地文本文件读取工具。

- 增加网页搜索工具。

- 为 Agent 增加多轮会话记忆。

- 使用 LangGraph 手动定义节点、状态和条件分支。

- 加入日志、异常处理和调用成本统计。

# 17. 一键复现命令汇总

## Windows PowerShell

cd C:\Users\JSJN\Desktop\Langgraph  
py -m venv venv  
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned  
.\venv\Scripts\Activate.ps1  
python -m pip install --upgrade pip  
pip install -U langchain langgraph langchain-deepseek python-dotenv  
python .\1_Introduction\react_agent_basic.py

## macOS / Linux

cd ~/Desktop/Langgraph  
python3 -m venv venv  
source venv/bin/activate  
python -m pip install --upgrade pip  
pip install -U langchain langgraph langchain-deepseek python-dotenv  
python 1_Introduction/react_agent_basic.py

# 18. 版本与兼容性说明

本手册以 2026 年 7 月的 DeepSeek API 和 LangChain 文档为依据。DeepSeek
当前推荐模型名称包括 deepseek-v4-flash 和 deepseek-v4-pro；旧名称
deepseek-chat 与 deepseek-reasoner 已进入弃用过渡期。ReAct
工具调用示例优先使用 deepseek-v4-flash。

# 19. 官方参考资料

**DeepSeek API Quick Start:** https://api-docs.deepseek.com/

**DeepSeek API Key:** https://platform.deepseek.com/api_keys

**LangChain ChatDeepSeek Integration:**
https://docs.langchain.com/oss/python/integrations/chat/deepseek
