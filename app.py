
from __future__ import annotations

from collections.abc import Generator

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

from agent import agent, llm

# [Agent 层]

def _run_agent(messages: list) -> Generator[tuple[list, dict | None], None, None]:
    """流式执行 Agent，逐步 yield (all_messages, step_info) 供 UI 实时渲染。

    Yields:
        (all_messages, step_info): 当前累积消息 + 本步描述（最后 yield 时 step_info 为 None）。
    """
    all_messages: list = []

    for step in agent.stream(
        input={"messages": messages},
        stream_mode="values",
    ):
        all_messages = step["messages"]
        msg = all_messages[-1]

        step_info: dict | None = None
        if isinstance(msg, AIMessage):
            if msg.tool_calls:
                names = [tc.get("name", "?") for tc in msg.tool_calls]
                step_info = {"icon": "🔧", "text": f"调用工具: {', '.join(names)}"}
            else:
                step_info = {"icon": "💬", "text": "生成回答…"}
        elif msg.type == "tool":
            step_info = {"icon": "📊", "text": f"获取 {msg.name} 结果…"}

        yield all_messages, step_info


# [UI 层]

def _model_label() -> str:
    """从 Agent 的 LLM 实例动态读取模型名称。"""
    return getattr(llm, "model_name", None) or "本地模型"


def render_sidebar() -> None:
    """渲染侧边栏。"""
    with st.sidebar:
        st.markdown("## 🤖 Text2SQL Agent")

        if st.button("新建对话", use_container_width=True, type="primary"):
            st.session_state.messages = []
            st.session_state.turn_steps = []
            st.rerun()

        st.divider()
        st.markdown(f"**🤖 模型**  \n`{_model_label()}`")
        st.markdown("**v1.0.0**")


def render_messages() -> None:
    """渲染对话历史"""
    msgs = st.session_state.messages
    steps_list: list[list[dict]] = st.session_state.get("turn_steps", [])
    turn_idx = 0
    i = 0

    while i < len(msgs):
        msg = msgs[i]

        if isinstance(msg, HumanMessage):
            with st.chat_message("user"):
                st.markdown(msg.content)
            i += 1
        else:
            with st.chat_message("assistant"):
                if turn_idx < len(steps_list):
                    with st.expander("🔍 执行过程", expanded=False):
                        for s in steps_list[turn_idx]:
                            st.caption(f"{s['icon']} {s['text']}")
                    turn_idx += 1

                while i < len(msgs) and not isinstance(msgs[i], HumanMessage):
                    m = msgs[i]
                    if isinstance(m, AIMessage) and m.content:
                        st.markdown(m.content)
                    i += 1


def handle_input(prompt: str) -> None:
    """先打印问题 → 实时流式推理 → 最终回复。"""

    with st.chat_message("user"):
        st.markdown(prompt)

    st.session_state.messages.append(HumanMessage(content=prompt))

    # 流式执行 Agent
    steps: list[dict] = []

    with st.chat_message("assistant"):
        progress_placeholder = st.empty()

        try:
            for all_msgs, step_info in _run_agent(st.session_state.messages):
                if step_info is not None:
                    steps.append(step_info)
                    # 实时更新
                    with progress_placeholder.container():
                        for s in steps:
                            st.caption(f"{s['icon']} {s['text']}")
        except Exception as e:
            st.error(f"Agent 执行异常: {e}")
            st.session_state.messages.pop()
            return

        # 清理实时进度，替换为折叠的最终记录
        progress_placeholder.empty()

        with st.expander("🔍 执行过程", expanded=False):
            for s in steps:
                st.caption(f"{s['icon']} {s['text']}")

        for m in reversed(all_msgs):
            if isinstance(m, AIMessage) and m.content:
                st.markdown(m.content)
                break

    # 保存到 session_state
    st.session_state.messages = all_msgs
    if "turn_steps" not in st.session_state:
        st.session_state.turn_steps = []
    st.session_state.turn_steps.append(steps)

    st.rerun()


def main() -> None:
    st.set_page_config(page_title="Text2SQL Agent", page_icon="🤖", layout="wide")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    render_sidebar()

    st.title("🤖 Text2SQL Agent")
    st.caption("输入自然语言查询，自动生成 SQL 并查询数据库")

    prompt = st.chat_input("请输入自然语言查询…")

    render_messages()

    if prompt:
        handle_input(prompt)

if __name__ == "__main__":
    main()
