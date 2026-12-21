
import streamlit as st
import hashlib
from io import BytesIO
from pypdf import PdfReader

from pdf_processor import extract_text_from_pdf
from ai_engine import ask_ai

from chat_storage import (
    initialize_database,
    create_conversation,
    get_all_conversations,
    get_messages,
    save_message,
    update_conversation_title
)


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📄",
    layout="wide"
)

initialize_database()


# ---------------- SESSION STATE ----------------

defaults = {
    "document_text": "",
    "document_hash": "",
    "pdf_name": "",
    "page_count": 0,
    "active_conversation_id": None,
    "messages": [],
    "chat_initialized": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# Load latest conversation when the app starts
if not st.session_state.chat_initialized:

    conversations = get_all_conversations()

    if conversations:
        chat_id = conversations[0][0]

        st.session_state.active_conversation_id = chat_id
        st.session_state.messages = get_messages(chat_id)

    st.session_state.chat_initialized = True


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background-color: #F7F8FC;
    color: #172033;
}

.block-container {
    padding-top: 2rem;
    max-width: 1250px;
}

[data-testid="stSidebar"] {
    background-color: white;
    border-right: 1px solid #E8EAF0;
}

.main-title {
    font-size: 34px;
    font-weight: 750;
    color: #172033;
}

.subtitle {
    color: #788197;
    margin-bottom: 25px;
}

.hero-card {
    background: linear-gradient(135deg, #172554, #3730A3);
    padding: 32px;
    border-radius: 18px;
    color: white;
    margin: 20px 0;
}

.hero-card h2 {
    color: white;
}

.hero-card p {
    color: #DCE3FF;
}

.feature-card {
    background: white;
    border: 1px solid #E8EAF0;
    border-radius: 14px;
    padding: 20px;
    min-height: 130px;
}

.feature-card h4 {
    color: #26345A;
}

.feature-card p {
    color: #788197;
    font-size: 13px;
}

.document-card {
    background: #F4F6FF;
    border: 1px solid #E0E5FF;
    padding: 15px;
    border-radius: 12px;
    margin: 12px 0;
}

.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 40px;
}

[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #EAECF2;
    border-radius: 14px;
    padding: 15px;
    margin-bottom: 12px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("## 📄 DocuMind AI")
    st.caption("YOUR PERSONAL DOCUMENT ASSISTANT")

    st.divider()

    # NEW CHAT BUTTON

    if st.button("＋ New Chat", use_container_width=True):

        new_id = create_conversation("New Chat")

        st.session_state.active_conversation_id = new_id
        st.session_state.messages = []

        st.rerun()

    st.divider()

    # CHAT HISTORY

    st.markdown("### 💬 Chat History")

    conversations = get_all_conversations()

    if conversations:

        for chat_id, title, created_at in conversations:

            is_active = (
                chat_id == st.session_state.active_conversation_id
            )

            button_label = (
                f"● {title}" if is_active else f"  {title}"
            )

            if st.button(
                button_label,
                key=f"chat_{chat_id}",
                use_container_width=True
            ):

                st.session_state.active_conversation_id = chat_id
                st.session_state.messages = get_messages(chat_id)

                st.rerun()

    else:
        st.caption("No conversations yet. Start a new chat!")

    st.divider()

    # PDF UPLOAD

    st.markdown("### 📁 Upload Document")

    uploaded_file = st.file_uploader(
        "Choose your PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:

        pdf_bytes = uploaded_file.getvalue()

        current_hash = hashlib.sha256(pdf_bytes).hexdigest()

        if current_hash != st.session_state.document_hash:

            with st.spinner("Analyzing your PDF..."):

                try:

                    document_text = extract_text_from_pdf(
                        BytesIO(pdf_bytes)
                    )

                    reader = PdfReader(BytesIO(pdf_bytes))

                    if document_text.strip():

                        st.session_state.document_text = document_text
                        st.session_state.document_hash = current_hash
                        st.session_state.pdf_name = uploaded_file.name
                        st.session_state.page_count = len(reader.pages)

                        st.success("PDF ready!")

                    else:
                        st.error("No readable text found in this PDF.")

                except Exception as error:
                    st.error(f"PDF processing failed: {error}")

    # DOCUMENT INFORMATION

    st.divider()

    st.markdown("### 📊 Document Details")

    if st.session_state.document_text:

        st.markdown(
            f"""
            <div class="document-card">
                <strong>📕 {st.session_state.pdf_name}</strong>
                <p style="color:#788197;font-size:13px;">
                    Document ready for analysis
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        col1, col2 = st.columns(2)

        col1.metric("Pages", st.session_state.page_count)

        col2.metric(
            "Words",
            len(st.session_state.document_text.split())
        )

    else:
        st.info("Upload a PDF to get started.")

    st.divider()

    st.caption("Powered by Python, Streamlit & Gemini AI")


# ---------------- MAIN WORKSPACE ----------------

st.markdown(
    '<div class="main-title">Document Workspace</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your documents. Your conversations. Your AI assistant.</div>',
    unsafe_allow_html=True
)


# ---------------- WELCOME SCREEN ----------------

if not st.session_state.active_conversation_id:

    st.markdown("""
    <div class="hero-card">
        <h2>Welcome to DocuMind AI!</h2>
        <p>
            Understand your documents through intelligent,
            AI-powered conversations.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="feature-card">
            <h4>📄 PDF Analysis</h4>
            <p>Extract information from your PDF documents.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card">
            <h4>🤖 AI Answers</h4>
            <p>Get intelligent answers using Gemini AI.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="feature-card">
            <h4>💬 Chat History</h4>
            <p>Save and revisit your conversations anytime.</p>
        </div>
        """, unsafe_allow_html=True)

    st.info("Click '+ New Chat' in the sidebar to begin.")


# ---------------- CHAT INTERFACE ----------------

else:

    conversations = get_all_conversations()

    active_chat = next(
        (
            chat for chat in conversations
            if chat[0] == st.session_state.active_conversation_id
        ),
        None
    )

    if active_chat:
        st.markdown(f"### 💬 {active_chat[1]}")

    st.divider()

    # DISPLAY SAVED MESSAGES

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if not st.session_state.messages:

        st.markdown("### 👋 Hello! I'm DocuMind AI.")

        st.write("Upload a PDF and ask me anything about it.")

        st.caption("Example questions:")

        st.write("• What is this document about?")
        st.write("• Summarize the important points.")
        st.write("• Explain the main topics.")

    # QUESTION INPUT

    question = st.chat_input(
        "Ask anything about your PDF...",
        disabled=not bool(st.session_state.document_text)
    )

    if question:

        chat_id = st.session_state.active_conversation_id

        # Check whether this is the first user question
        is_first_question = not any(
            message["role"] == "user"
            for message in st.session_state.messages
        )

        # Save the user question
        save_message(chat_id, "user", question)

        # Automatically generate conversation title
        if is_first_question:

            title = question.strip().replace("\n", " ")

            if len(title) > 40:
                title = title[:40].rstrip() + "..."

            update_conversation_title(chat_id, title)

        # Keep previous messages for follow-up questions
        history = st.session_state.messages.copy()

        try:

            with st.spinner("DocuMind AI is thinking..."):

                answer = ask_ai(
                    st.session_state.document_text,
                    question,
                    history
                )

                if not answer:
                    answer = "I couldn't generate an answer. Please try again."

            # Save AI response
            save_message(chat_id, "assistant", answer)

            # Reload messages from database
            st.session_state.messages = get_messages(chat_id)

            st.rerun()

        except Exception as error:

            st.error(f"Something went wrong: {error}")
