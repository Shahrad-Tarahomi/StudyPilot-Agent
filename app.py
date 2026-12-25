from uuid import uuid4
from database.memory import rename_chat
from database.memory import (

    init_db,
    save_turn,
    list_chats,
    load_chat,
    delete_chat
)
import time
import streamlit as st
from tools.document_manager import save_document
from agent.api_errors import error_message
from agent.core import StudyAgent
from tools.file_manager import list_documents
from rag.indexer import index_document
from tools.file_manager import DOCUMENTS_DIR
from rag.vector_store import (
    get_document_stats,
    delete_document_embeddings
)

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
@st.dialog("Delete Document")
def confirm_delete_document(filename):

    st.warning(
        "Are you sure you want to delete this document?"
    )

    st.code(filename)

    st.caption(
        "The original file and its embeddings "
        "will be deleted. Saved chats may retain excerpts."
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Delete",
            icon=":material/delete:",
            type="primary",
            width="stretch",
            key="confirm_document_delete"
        ):

            try:

                if filename not in list_documents():
                    raise ValueError("Invalid document.")

                file_path = DOCUMENTS_DIR / filename

                delete_document_embeddings(filename)

                file_path.unlink()

                st.session_state["document_notice"] = (
                    f"Deleted: {filename}"
                )

            except Exception as error:

                st.error(str(error))
                return

            st.rerun()

    with col2:

        if st.button(
            "Cancel",
            width="stretch",
            key="cancel_document_delete"
        ):

            st.rerun()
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

        col1, col2 = st.columns([5, 1], gap="small")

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
                    [
                        {
                            "role": message["role"],
                            "content": message["content"]
                        }
                        for message in history
                    ]
                )

                st.rerun()

        with col2:

            with st.popover(
                ":material/more_horiz:",
                key=f"menu_{chat_id}",
                help="Chat options",
                width="stretch"
            ):

                if st.button(
                    "Rename",
                    icon=":material/edit:",
                    key=f"rename_{chat_id}",
                    width="stretch",
                    type="tertiary"
                ):
                    confirm_rename(chat_id, title)

                if st.button(
                    "Delete",
                    icon=":material/delete:",
                    key=f"delete_{chat_id}",
                    width="stretch",
                    type="tertiary"
                ):
                    confirm_delete(chat_id)


    st.divider()
    st.subheader("📤 Upload Documents")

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

            filename = uploaded_file.name

            data = uploaded_file.getvalue()

            file_path = DOCUMENTS_DIR / filename

            try:

                try:

                    save_document(filename, data)

                except FileExistsError:

                    if (
                        file_path.is_symlink()
                        or not file_path.is_file()
                        or file_path.read_bytes() != data
                    ):
                        st.warning(
                            f"Another file exists: {filename}"
                        )
                        continue

                    st.info(f"Re-indexing: {filename}")

                progress = st.progress(
                    0.0,
                    text="Preparing document..."
                )

                def update_progress(value):

                    progress.progress(
                        value,
                        text=f"Indexing: {int(value * 100)}%"
                    )

                with st.spinner("Processing document..."):

                    count = index_document(
                        file_path,
                        progress_callback=update_progress
                    )

                st.success(
                    f"✅ {filename} | {count} chunks indexed"
                )

            except Exception as error:

                st.error(f"{filename}: {error}")

    st.divider()
    st.subheader("My Documents")

    if "document_notice" in st.session_state:

        st.success(
            st.session_state.pop("document_notice")
        )

    documents = list_documents()

    stats = get_document_stats()

    st.caption(
        f"{len(documents)} Documents  •  "
        f"{sum(stats.values())} Chunks"
    )

    if documents:

        for document in documents:

            file_path = DOCUMENTS_DIR / document

            size_mb = file_path.stat().st_size / (1024 ** 2)

            chunk_count = stats.get(document, 0)

            extension = file_path.suffix.lower()

            icon = (
                ":material/picture_as_pdf:"
                if extension == ".pdf"
                else ":material/slideshow:"
            )

            with st.container(border=True):

                st.write(f"{icon} **{document}**")

                st.caption(
                    f"{size_mb:.2f} MB  •  "
                    f"{chunk_count} chunks"
                )

                if chunk_count > 0:

                    st.badge(
                        "Indexed",
                        icon=":material/check_circle:",
                        color="green"
                    )

                else:

                    st.badge(
                        "Not Indexed",
                        icon=":material/warning:",
                        color="orange"
                    )

                col1, col2 = st.columns(2)

                with col1:

                    if st.button(
                        "Re-index",
                        icon=":material/refresh:",
                        key=f"reindex_{document}",
                        width="stretch",
                        disabled=extension not in {".pdf", ".pptx"}
                    ):

                        try:

                            progress = st.progress(0.0)

                            with st.spinner("Indexing..."):

                                count = index_document(
                                    file_path,
                                    progress_callback=progress.progress
                                )

                            st.session_state["document_notice"] = (
                                f"{count} chunks indexed successfully!"
                            )

                            st.rerun()

                        except Exception as error:

                            st.error(str(error))

                with col2:

                    if st.button(
                        "Delete",
                        icon=":material/delete:",
                        key=f"delete_doc_{document}",
                        width="stretch"
                    ):

                        confirm_delete_document(document)

    else:

        st.info("No documents found.")

    st.divider()

    st.caption("StudyPilot v1.0")
    st.caption("Developed by Shahrad Tarahomi")

def display_sources(sources):

    if not sources:
        return

    with st.expander(
        f"Sources ({len(sources)})",
        icon=":material/menu_book:"
    ):

        for index, source in enumerate(
            sources,
            start=1
        ):

            metadata = source["metadata"]

            filename = metadata.get(
                "filename",
                "Unknown"
            )

            score = source.get("score")

            with st.container(border=True):

                st.markdown(
                    f"**[S{source.get('source_id', index)}] {filename}**"
                )

                if "slide_number" in metadata:

                    st.caption(
                        f"Slide {metadata['slide_number']}"
                    )

                elif "page_number" in metadata:

                    st.caption(
                        f"Page {metadata['page_number']}"
                    )
                if source.get("rerank_score") is not None:

                    st.caption(
                        f"Relevance Score: "
                        f"{source['rerank_score']:.4f}"
                    )

                elif source.get("rrf_score") is not None:

                    st.caption(
                        f"Hybrid Score: {source['rrf_score']:.4f}"
                    )

                elif score is not None:

                    st.caption(
                        f"Similarity: {score:.4f}"
                    )
                if source.get("quote"):

                    st.caption(
                        f"Verified excerpt [S{source['source_id']}]"
                    )

                    st.info(source["quote"])

                    st.caption("Original document text")
                st.text(source["text"])
# Main page
st.title("StudyPilot AI")

st.caption(
    "Learn smarter, explore your documents and master your courses."
)


# Display previous messages

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            display_sources(
                message.get("sources", [])
            )

            tokens = message.get("tokens")
            if tokens:

                st.caption(
                    f":material/toll: {tokens:,} tokens"
                )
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

        placeholder = st.empty()

        def update_response(text):

            if text:

                placeholder.markdown(
                    text + " ▌"
                )

                time.sleep(0.04)

            else:

                placeholder.empty()
        try:

            with st.spinner("در حال پردازش سؤال..."):

                answer = agent.chat(
                    prompt,
                    chat_id=st.session_state.chat_id,
                    on_text=update_response
                )

                save_turn(
                    st.session_state.chat_id,
                    prompt,
                    answer,
                    agent.last_sources
                )

            placeholder.markdown(answer)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": agent.last_sources,
                "tokens": agent.last_tokens
            })

            st.rerun()

        except Exception as error:

            placeholder.empty()

            del agent.messages[previous_length:]

            st.session_state.messages.pop()

            st.error(
                error_message(error),
                icon=":material/error:"
            )

            print(
                f"[ERROR] {type(error).__name__}"
            )
