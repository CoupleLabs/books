#!/usr/bin/env python3
"""Execute chapter 8.3.1 offline; reject an answer-only false positive."""
from pathlib import Path
import re

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult


class SearchModel(BaseChatModel):
    answer_only: bool = False

    @property
    def _llm_type(self):
        return "chapter-eight-evidence-probe"

    def bind_tools(self, tools, **kwargs):
        assert [tool.name for tool in tools] == ["fixed_search"]
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        if self.answer_only or isinstance(messages[-1], ToolMessage):
            reply = AIMessage(content="测试夹具日期是 2026-05-09。")
        else:
            reply = AIMessage(content="", tool_calls=[{
                "name": "fixed_search",
                "args": {"query": "测试夹具日期"},
                "id": "search-fixture",
                "type": "tool_call",
            }])
        return ChatResult(generations=[ChatGeneration(message=reply)])


def main():
    chapter = Path(__file__).resolve().parents[1] / "ai-agent-best-practices/chapters/08-testing-debugging.md"
    section = chapter.read_text().split("### 8.3.1 ", 1)[1].split("### 8.3.2 ", 1)[0]
    blocks = re.findall(r"^```python\n(.*?)^```", section, re.M | re.S)
    assert len(blocks) == 1
    namespace = {}
    exec(compile(blocks[0], str(chapter), "exec"), namespace)
    test = namespace["test_agent_uses_search_tool"]
    test(model=SearchModel())
    print("PASS: chapter example verifies tool request, execution, correlated result and answer")

    # The old assertion accepted this exact text even when no tool ran.
    assert "2026-05-09" in "测试夹具日期是 2026-05-09。"
    try:
        test(model=SearchModel(answer_only=True))
    except AssertionError:
        print("PASS: correct date without a tool call is rejected")
    else:
        raise AssertionError("Answer-only false positive was accepted")


if __name__ == "__main__":
    main()
