import time

import streamlit as st
from agent.react_agent import ReactAgent

# ============ 页面配置 ============
st.set_page_config(
    page_title="智扫通 - 智能客服",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============ 自定义CSS ============
st.markdown("""
<style>
    /* ========== 全局样式 ========== */
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700&display=swap');

    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
        font-family: 'Noto Sans SC', sans-serif;
    }

    /* ========== 主标题区 ========== */
    .main-header {
        text-align: center;
        padding: 20px 0 10px 0;
        margin-bottom: 10px;
    }
    .main-header h1 {
        font-size: 2.5rem !important;
        font-weight: 700;
        background: linear-gradient(90deg, #60a5fa, #a78bfa, #f472b6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0;
        letter-spacing: 2px;
    }
    .main-header p {
        color: #94a3b8;
        font-size: 1rem;
        margin-top: 8px;
        letter-spacing: 1px;
    }

    /* ========== 聊天消息气泡 ========== */
    .chat-container {
        max-width: 900px;
        margin: 0 auto;
    }

    /* 用户消息 */
    .user-message {
        background: linear-gradient(135deg, #3b82f6, #2563eb);
        color: white;
        padding: 14px 20px;
        border-radius: 20px 20px 4px 20px;
        margin: 8px 0 8px auto;
        max-width: 80%;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
        font-size: 0.95rem;
        line-height: 1.6;
        animation: slideInRight 0.3s ease-out;
    }

    /* 助手消息 */
    .assistant-message {
        background: linear-gradient(135deg, #1e293b, #334155);
        color: #e2e8f0;
        padding: 14px 20px;
        border-radius: 20px 20px 20px 4px;
        margin: 8px auto 8px 0;
        max-width: 85%;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        border: 1px solid rgba(148, 163, 184, 0.15);
        font-size: 0.95rem;
        line-height: 1.7;
        animation: slideInLeft 0.3s ease-out;
    }

    /* 消息中的头像 */
    .message-avatar {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
        margin-right: 10px;
        flex-shrink: 0;
    }
    .user-avatar {
        background: linear-gradient(135deg, #3b82f6, #1d4ed8);
        box-shadow: 0 2px 8px rgba(59, 130, 246, 0.4);
    }
    .bot-avatar {
        background: linear-gradient(135deg, #8b5cf6, #6d28d9);
        box-shadow: 0 2px 8px rgba(139, 92, 246, 0.4);
    }

    /* 消息行布局 */
    .message-row {
        display: flex;
        align-items: flex-start;
        margin: 12px 0;
    }
    .message-row.user {
        flex-direction: row-reverse;
    }
    .message-row.user .message-avatar {
        margin-right: 0;
        margin-left: 10px;
    }

    /* ========== 欢迎卡片 ========== */
    .welcome-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.9), rgba(15, 23, 42, 0.95));
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 20px;
        padding: 40px;
        text-align: center;
        margin: 20px auto;
        max-width: 700px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        animation: fadeInUp 0.6s ease-out;
    }
    .welcome-card h2 {
        color: #f8fafc;
        font-size: 1.5rem;
        margin-bottom: 12px;
    }
    .welcome-card p {
        color: #94a3b8;
        font-size: 0.95rem;
        line-height: 1.8;
    }
    .welcome-icon {
        font-size: 3rem;
        margin-bottom: 16px;
    }

    /* ========== 快捷按钮 ========== */
    .quick-btn {
        background: linear-gradient(135deg, #1e293b, #334155);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 12px;
        padding: 10px 16px;
        color: #cbd5e1;
        font-size: 0.85rem;
        cursor: pointer;
        transition: all 0.3s ease;
        text-align: left;
        width: 100%;
        margin: 4px 0;
    }
    .quick-btn:hover {
        background: linear-gradient(135deg, #334155, #475569);
        border-color: #60a5fa;
        transform: translateX(4px);
        box-shadow: 0 4px 12px rgba(96, 165, 250, 0.2);
    }

    /* ========== 侧边栏 ========== */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
        border-right: 1px solid rgba(148, 163, 184, 0.1);
    }
    [data-testid="stSidebar"] .stMarkdown {
        color: #cbd5e1;
    }

    /* ========== 输入框美化 ========== */
    .stChatInputContainer {
        max-width: 900px;
        margin: 0 auto;
    }
    [data-testid="stChatInput"] {
        background: linear-gradient(135deg, #1e293b, #334155) !important;
        border: 1px solid rgba(148, 163, 184, 0.25) !important;
        border-radius: 16px !important;
        color: #f1f5f9 !important;
    }
    [data-testid="stChatInput"]::placeholder {
        color: #64748b !important;
    }

    /* ========== 分隔线 ========== */
    .custom-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, #60a5fa, transparent);
        margin: 20px 0;
        border: none;
    }

    /* ========== 动画 ========== */
    @keyframes slideInRight {
        from { opacity: 0; transform: translateX(30px); }
        to { opacity: 1; transform: translateX(0); }
    }
    @keyframes slideInLeft {
        from { opacity: 0; transform: translateX(-30px); }
        to { opacity: 1; transform: translateX(0); }
    }
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }

    /* ========== 加载动画 ========== */
    .typing-indicator {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 14px 20px;
    }
    .typing-indicator span {
        width: 8px;
        height: 8px;
        background: #60a5fa;
        border-radius: 50%;
        animation: typingBounce 1.4s infinite ease-in-out both;
    }
    .typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
    .typing-indicator span:nth-child(2) { animation-delay: -0.16s; }
    @keyframes typingBounce {
        0%, 80%, 100% { transform: scale(0); }
        40% { transform: scale(1); }
    }

    /* ========== 状态标签 ========== */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(34, 197, 94, 0.15);
        color: #4ade80;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        border: 1px solid rgba(34, 197, 94, 0.3);
    }
    .status-dot {
        width: 6px;
        height: 6px;
        background: #4ade80;
        border-radius: 50%;
        animation: pulse 2s infinite;
    }

    /* ========== 功能卡片 ========== */
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 10px;
        margin-top: 16px;
    }
    .feature-item {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 12px;
        padding: 12px;
        text-align: center;
        transition: all 0.3s ease;
    }
    .feature-item:hover {
        border-color: rgba(96, 165, 250, 0.4);
        transform: translateY(-2px);
    }
    .feature-icon {
        font-size: 1.5rem;
        margin-bottom: 4px;
    }
    .feature-text {
        font-size: 0.75rem;
        color: #94a3b8;
    }

    /* ========== 隐藏Streamlit默认元素 ========== */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* ========== 滚动条美化 ========== */
    ::-webkit-scrollbar {
        width: 6px;
    }
    ::-webkit-scrollbar-track {
        background: transparent;
    }
    ::-webkit-scrollbar-thumb {
        background: #475569;
        border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #64748b;
    }
</style>
""", unsafe_allow_html=True)


# ============ 初始化 ============
@st.cache_resource
def get_agent():
    return ReactAgent()


if "agent" not in st.session_state:
    st.session_state["agent"] = get_agent()
if "messages" not in st.session_state:
    st.session_state["messages"] = []


# ============ 侧边栏 ============
with st.sidebar:
    st.markdown("""
        <div style="text-align: center; padding: 10px 0 20px 0;">
            <div style="font-size: 3rem; margin-bottom: 8px;">🤖</div>
            <h2 style="color: #f8fafc; margin: 0; font-size: 1.3rem;">智扫通</h2>
            <p style="color: #64748b; font-size: 0.8rem; margin-top: 4px;">扫地机器人智能客服</p>
            <div class="status-badge" style="margin-top: 10px;">
                <span class="status-dot"></span>
                <span>服务在线</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # 功能介绍
    st.markdown("""
        <h4 style="color: #f8fafc; font-size: 0.9rem; margin-bottom: 12px;">🎯 核心功能</h4>
    """, unsafe_allow_html=True)
    st.markdown("""
        <div class="feature-grid">
            <div class="feature-item">
                <div class="feature-icon">💬</div>
                <div class="feature-text">智能问答</div>
            </div>
            <div class="feature-item">
                <div class="feature-icon">📚</div>
                <div class="feature-text">知识检索</div>
            </div>
            <div class="feature-item">
                <div class="feature-icon">📊</div>
                <div class="feature-text">使用报告</div>
            </div>
            <div class="feature-item">
                <div class="feature-icon">🔧</div>
                <div class="feature-text">故障排查</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # 快捷提问
    st.markdown("""
        <h4 style="color: #f8fafc; font-size: 0.9rem; margin-bottom: 12px;">⚡ 快捷提问</h4>
    """, unsafe_allow_html=True)

    quick_questions = [
        ("📖", "扫地机器人如何选购？"),
        ("🔧", "机器人无法回充怎么办？"),
        ("🧹", "如何清理尘盒和滤网？"),
        ("📊", "给我生成我的使用报告"),
        ("💡", "扫地机器人常见故障有哪些？"),
        ("🔋", "电池保养注意事项"),
    ]

    for emoji, question in quick_questions:
        if st.button(f"{emoji} {question}", key=f"quick_{question}", use_container_width=True):
            st.session_state["quick_prompt"] = question
            st.rerun()

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # 清除对话
    if st.button("🗑️ 清除对话", use_container_width=True, type="secondary"):
        st.session_state["messages"] = []
        st.session_state.pop("quick_prompt", None)
        st.rerun()

    st.markdown("""
        <div style="position: fixed; bottom: 20px; left: 20px; right: 20px;">
            <p style="color: #475569; font-size: 0.7rem; text-align: center;">
                Powered by LangChain + RAG
            </p>
        </div>
    """, unsafe_allow_html=True)


# ============ 主区域 ============
# 标题
st.markdown("""
    <div class="main-header">
        <h1>🤖 智扫通智能客服</h1>
        <p>基于 RAG 技术的扫地机器人专业问答助手</p>
    </div>
""", unsafe_allow_html=True)

# 聊天容器
st.markdown('<div class="chat-container">', unsafe_allow_html=True)

# 欢迎界面（无消息时显示）
if not st.session_state["messages"]:
    st.markdown("""
        <div class="welcome-card">
            <div class="welcome-icon">👋</div>
            <h2>您好，我是智扫通</h2>
            <p>
                我是您的扫地机器人专属智能助手，可以为您解答选购、使用、保养、故障排查等各类问题。<br><br>
                我还可以为您生成个性化的使用报告，分析您的清扫习惯和机器运行状态。<br><br>
                <span style="color: #60a5fa;">👈 点击左侧快捷问题开始体验，或在下方输入框直接提问</span>
            </p>
        </div>
    """, unsafe_allow_html=True)

# 渲染历史消息
for msg in st.session_state["messages"]:
    role = msg["role"]
    content = msg["content"]

    if role == "user":
        st.markdown(f"""
            <div class="message-row user">
                <div class="message-avatar user-avatar">👤</div>
                <div class="user-message">{content}</div>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div class="message-row">
                <div class="message-avatar bot-avatar">🤖</div>
                <div class="assistant-message">{content}</div>
            </div>
        """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# ============ 处理输入 ============
# 检查快捷提问
prompt = None
if "quick_prompt" in st.session_state:
    prompt = st.session_state.pop("quick_prompt")
    # 这里不需要 rerun，直接处理即可

# 正常输入
chat_input = st.chat_input("💬 请输入您想咨询的问题...")
if chat_input:
    prompt = chat_input

if prompt:
    # 添加用户消息
    st.session_state["messages"].append({"role": "user", "content": prompt})

    # 显示用户消息
    st.markdown(f"""
        <div class="message-row user">
            <div class="message-avatar user-avatar">👤</div>
            <div class="user-message">{prompt}</div>
        </div>
    """, unsafe_allow_html=True)

    # 流式输出助手回复
    with st.spinner(""):
        # 显示思考中动画
        thinking_placeholder = st.empty()
        thinking_placeholder.markdown("""
            <div class="message-row">
                <div class="message-avatar bot-avatar">🤖</div>
                <div class="assistant-message">
                    <div class="typing-indicator">
                        <span></span><span></span><span></span>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        # 流式获取回复
        def stream_with_delay(generator):
            for chunk in generator:
                for char in chunk:
                    time.sleep(0.015)
                    yield char

        res_stream = st.session_state["agent"].execute_stream(
            history=st.session_state["messages"]
        )

        # 清空思考动画
        thinking_placeholder.empty()

        # 显示流式回复
        response_container = st.empty()
        full_response = ""

        for chunk in stream_with_delay(res_stream):
            full_response += chunk
            response_container.markdown(f"""
                <div class="message-row">
                    <div class="message-avatar bot-avatar">🤖</div>
                    <div class="assistant-message">{full_response}</div>
                </div>
            """, unsafe_allow_html=True)

    # 保存完整回复到历史
    st.session_state["messages"].append({"role": "assistant", "content": full_response})

    # 刷新页面以正确渲染历史消息
    st.rerun()
