import ast
import operator
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_deepseek import ChatDeepSeek

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    raise RuntimeError("没有读取到 DEEPSEEK_API_KEY，请检查 .env 文件。")

# 只允许基本数学运算，避免直接使用 eval。
_OPERATORS = {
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

def _calculate(node):
    if isinstance(node, ast.Expression):
        return _calculate(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
        return _OPERATORS[type(node.op)](_calculate(node.left), _calculate(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPERATORS:
        return _OPERATORS[type(node.op)](_calculate(node.operand))
    raise ValueError("表达式包含不支持的内容。")

@tool
def calculator(expression: str) -> str:
    """计算只包含数字、括号和基本运算符的数学表达式。"""
    try:
        tree = ast.parse(expression, mode="eval")
        return str(_calculate(tree))
    except Exception as exc:
        return f"计算失败：{exc}"

llm = ChatDeepSeek(
    model="deepseek-v4-flash",
    temperature=0,
    max_retries=2,
)

agent = create_agent(
    model=llm,
    tools=[calculator],
    system_prompt=(
        "你是一个数学计算 Agent。"
        "你只能处理数学计算问题。"
        "遇到计算问题时，必须调用 calculator 工具。"
        "如果用户的问题与数学计算无关，请回答："
        "抱歉，我只能处理数学计算问题。"
    )
)

while True:
    user_input = input("你：").strip()

    if user_input.lower() in {"exit", "quit", "退出"}:
        print("Agent：再见！")
        break

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": user_input,
                }
            ]
        }
    )

    print("Agent：", result["messages"][-1].content)

##print(result["messages"][-1].content)

for message in result["messages"]:
    print("-" * 60)
    print(type(message).__name__)
    print(message)