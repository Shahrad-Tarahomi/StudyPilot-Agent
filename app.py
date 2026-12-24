from uuid import uuid4
from database.memory import (
    init_db,
    save_turn,
    list_chats,
    load_chat,
    delete_chat,
    rename_chat,
)

import streamlit as st
from tools.document_manager import save_document

from agent.core import StudyAgent
from tools.file_manager import list_documents


# Page configuration
st.set_page_config(
    page_title="StudyPilot AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Custom CSS
st.html("""
<style>

.stApp {
    font-family: Tahoma, sans-serif;
}

[data-testid="stChatMessage"] {
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 12px;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] h1,
[data-testid="stChatMessage"] h2,
[data-testid="stChatMessage"] h3,
[data-testid="stChatMessage"] h4,
[data-testid="stChatMessage"] td,
[data-testid="stChatMessage"] th {
    direction: rtl;
    text-align: right;
    line-height: 2;
    font-family: Tahoma, sans-serif;
}

pre, code {
    direction: ltr !important;
    text-align: left !important;
    unicode-bidi: isolate;
}

textarea {
    direction: rtl;
    text-align: right;
}

</style>
""")


# Initialize Agent
init_db()


@st.dialog("Delete Chat")
def confirm_delete(chat_id):

    st.warning(
        "Are you sure you want to delete this conversation?"
    )

    st.caption("This action cannot be undone.")

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "🗑️ Delete",
            type="primary",
            width="stretch"
        ):

            delete_chat(chat_id)

            if st.session_state.chat_id == chat_id:

                st.session_state.chat_id = str(uuid4())

                st.session_state.messages = []

                st.session_state.agent = StudyAgent()

            st.rerun()

    with col2:

        if st.button("Cancel", width="stretch"):

            st.rerun()

# Initialize chat session
if "chat_id" not in st.session_state:

    st.session_state.chat_id = str(uuid4())

    st.session_state.agent = StudyAgent()

    st.session_state.messages = []

@st.dialog("Rename Chat")
def confirm_rename(chat_id, title):

    new_title = st.text_input(
        "New name",
        value=title,
        max_chars=60,
        key=f"title_{chat_id}"
    )

    if st.button("Save", type="primary"):

        if new_title.strip():

            rename_chat(chat_id, new_title.strip())
            st.rerun()

        else:
            st.warning("Enter a name.")
# Sidebar
with st.sidebar:

    st.title("🎓 StudyPilot")

    st.caption("Your AI Academic Assistant")

    if st.button("➕ New Chat", width="stretch"):

        st.session_state.chat_id = str(uuid4())

        st.session_state.messages = []

        st.session_state.agent = StudyAgent()

        st.rerun()


    st.divider()

    st.subheader("💬 Chat History")

    chats = list_chats()

    if not chats:
        st.caption("No conversations yet.")

    for chat_id, title in chats:

        col1, col2, col3 = st.columns([4, 1, 1])

        with col1:

            if st.button(
                title,
                key=f"chat_{chat_id}",
                width="stretch"
            ):

                history = load_chat(chat_id)

                st.session_state.chat_id = chat_id

                st.session_state.messages = history

                st.session_state.agent = StudyAgent()

                st.session_state.agent.messages.extend(
                    history
                )

                st.rerun()

        with col2:

            if st.button(
                "🗑️",
                key=f"delete_{chat_id}",
                help="Delete conversation",
                width="stretch"
            ):

                confirm_delete(chat_id)
        with col3:

            if st.button(
                "✏️",
                key=f"rename_{chat_id}",
                help="Rename chat",
                width="stretch"
            ):

                confirm_rename(chat_id, title)


    st.divider()
    st.subheader("📤 Upload Documents")

    st.caption("Use trusted files. Questions, filenames and extracted text may be sent to Groq.")

    with st.form("upload_form", clear_on_submit=True):

        uploaded_files = st.file_uploader(
            "Upload your educational files",
            type=["pdf", "pptx"],
            accept_multiple_files=True
        )

        submitted = st.form_submit_button(
            "📥 Save Documents",
            width="stretch"
        )

    if submitted:

        if not uploaded_files:
            st.warning("Please select a file.")

        for uploaded_file in uploaded_files:

            try:

                save_document(
                    uploaded_file.name,
                    uploaded_file.getvalue()
                )

                st.success(
                    f"Saved: {uploaded_file.name}"
                )

            except FileExistsError:

                st.warning(
                    f"Already exists: {uploaded_file.name}"
                )

            except ValueError as error:

                st.error(str(error))

            except OSError:

                st.error("Could not save the file.")

    st.divider()
    st.subheader("📚 My Documents")

    documents = list_documents()

    if documents:

        for document in documents:
            st.text(f"📄 {document}")

    else:
        st.info("No documents found.")

    st.divider()

    st.caption("StudyPilot")
    st.caption("Developed by Shahrad Tarahomi")


# Main page
st.title("StudyPilot AI")

st.caption(
    "Learn smarter, explore your documents and master your courses."
)


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# Chat input
if prompt := st.chat_input("سؤالت رو اینجا بنویس..."):

    with st.chat_message("user"):
        st.markdown(prompt)

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    agent = st.session_state.agent
    previous_length = len(agent.messages)

    with st.chat_message("assistant"):

        try:
            with st.spinner("در حال بررسی درخواست شما..."):

                answer = agent.chat(prompt)

                save_turn(
                    st.session_state.chat_id,
                    prompt,
                    answer
                )

            st.markdown(answer)
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

            st.rerun()

        except Exception as error:

            del agent.messages[previous_length:]
            st.session_state.messages.pop()

            st.error(
                "خطایی در پردازش درخواست رخ داد. اتصال را بررسی کن."
            )

            print(type(error).__name__)
