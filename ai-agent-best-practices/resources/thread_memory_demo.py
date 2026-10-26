#!/usr/bin/env python3
"""Compare agent message history locally; install chapter 1's pinned dependencies.

No provider model or API key is used. The model reports the human messages it
actually receives, so this demonstrates state transport, not model recall.
"""
from langchain.agents import create_agent
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.checkpoint.memory import InMemorySaver


class HistoryProbe(BaseChatModel):
    @property
    def _llm_type(self):
        return "local-history-probe"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        human_texts = [message.content for message in messages if isinstance(message, HumanMessage)]
        return ChatResult(generations=[ChatGeneration(
            message=AIMessage(content=" | ".join(human_texts))
        )])


def invoke(agent, text, thread_id=None):
    config = {"configurable": {"thread_id": thread_id}} if thread_id else None
    return agent.invoke({"messages": [{"role": "user", "content": text}]}, config=config)


def check(result, expected_inputs):
    messages = result["messages"]
    assert [message.type for message in messages] == ["human", "ai"] * len(expected_inputs)
    assert [message.content for message in messages if isinstance(message, HumanMessage)] == expected_inputs
    assert messages[-1].content == " | ".join(expected_inputs)


def main():
    first = "我的项目叫纸舟。"
    second = "我的项目叫什么？"

    stateless = create_agent(model=HistoryProbe(), tools=[])
    first_result = invoke(stateless, first)
    check(first_result, [first])
    check(invoke(stateless, second), [second])
    print("PASS: no checkpointer -> second call contains only the new input")

    saver = InMemorySaver()
    threaded = create_agent(model=HistoryProbe(), tools=[], checkpointer=saver)
    check(invoke(threaded, first, "reader-a"), [first])
    check(invoke(threaded, second, "reader-a"), [first, second])
    print("PASS: same saver + same thread_id -> second call includes both inputs")

    check(invoke(threaded, second, "reader-b"), [second])
    print("PASS: same saver + different thread_id -> previous thread history absent")

    fresh = create_agent(model=HistoryProbe(), tools=[], checkpointer=InMemorySaver())
    check(invoke(fresh, second, "reader-a"), [second])
    print("PASS: fresh in-memory saver + same thread_id -> previous saver history absent")
    print("Offline state-flow verification only; no model recall, training, or disk persistence tested.")


if __name__ == "__main__":
    main()
