#!/usr/bin/env python3
"""Run chapter 1's Python block with a deterministic model, without API calls.

Install the chapter's LangChain dependencies before running this script.
This checks tool dispatch and message flow, not a provider's model behavior.
"""
from pathlib import Path
import ast
import re

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult


class ScriptedModel(BaseChatModel):
    @property
    def _llm_type(self):
        return "chapter-one-offline-smoke"

    def bind_tools(self, tools, **kwargs):
        assert [tool.name for tool in tools] == ["search_ai_news"]
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        if isinstance(messages[-1], ToolMessage):
            assert messages[-1].name == "search_ai_news"
            assert messages[-1].tool_call_id == "intro-search"
            assert "模拟搜索结果：" in messages[-1].content
            response = AIMessage(content="离线验证完成：已收到模拟搜索工具结果。")
        else:
            response = AIMessage(content="", tool_calls=[{
                "name": "search_ai_news",
                "args": {"query": "AI Agent 近期动态"},
                "id": "intro-search",
                "type": "tool_call",
            }])
        return ChatResult(generations=[ChatGeneration(message=response)])


def main():
    chapter = Path(__file__).resolve().parents[1] / "ai-agent-best-practices/chapters/01-introduction.md"
    blocks = re.findall(r"^```python\n(.*?)^```", chapter.read_text(), re.M | re.S)
    assert len(blocks) == 1, "Expected one runnable chapter 1 Python example"
    tree = ast.parse(blocks[0])
    replacements = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "create_agent":
            for keyword in node.keywords:
                if keyword.arg == "model":
                    keyword.value = ast.Name(id="offline_model", ctx=ast.Load())
                    replacements += 1
    assert replacements == 1, "Expected one model argument"
    namespace = {"offline_model": ScriptedModel()}
    exec(compile(ast.fix_missing_locations(tree), str(chapter), "exec"), namespace)
    messages = namespace["result"]["messages"]
    assert [message.type for message in messages] == ["human", "ai", "tool", "ai"]
    assert messages[1].tool_calls[0]["args"] == {"query": "AI Agent 近期动态"}
    assert messages[-1].content == "离线验证完成：已收到模拟搜索工具结果。"
    print("PASS: chapter example executed human -> AI tool call -> tool result -> AI response (offline)")


if __name__ == "__main__":
    main()
