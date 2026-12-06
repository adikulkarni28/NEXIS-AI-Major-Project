
import gradio as gr
import sys
from pathlib import Path

# ---------------- PROJECT CONFIGURATION ----------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))


# ---------------- IMPORTS ----------------

from security.authentication import hash_password, login_user

from database.user_database import (
    create_users_table,
    register_user
)

from database.chat_database import (
    create_chat_table,
    save_message,
    get_chat_history,
    clear_chat_history
)

from rag.pdf_processor import extract_text_from_pdf
from rag.text_chunker import split_text_into_chunks
from rag.embedding_manager import EmbeddingManager
from rag.qa_engine import QAEngine


# ---------------- DATABASE INITIALIZATION ----------------

create_users_table()
create_chat_table()

embedding_manager = EmbeddingManager()


# ---------------- USER-SPECIFIC QA ENGINES ----------------

qa_engines = {}


def get_qa_engine(user_id):
    """Get or create a QA engine for a specific user."""

    if user_id not in qa_engines:
        qa_engines[user_id] = QAEngine(
            user_id=user_id
        )

    return qa_engines[user_id]


# ---------------- REGISTRATION ----------------

def register(username, email, password):

    if not username.strip() or not email.strip() or not password:
        return "Please fill in all fields."

    if len(password) < 8:
        return "Password must contain at least 8 characters."

    password_hash = hash_password(password)

    success = register_user(
        username.strip(),
        email.strip(),
        password_hash
    )

    if success:
        return "Registration successful! Please log in."

    return "This email is already registered."


# ---------------- LOGIN ----------------

def authenticate(email, password):

    if not email.strip() or not password:
        return (
            "Please enter your email and password.",
            None,
            gr.update(),
            gr.update(),
            []
        )

    user = login_user(email, password)

    if user:

        previous_history = get_chat_history(
            user["id"]
        )

        return (
            f"Welcome to NEXIS AI, {user['username']}!",
            user,
            gr.update(visible=False),
            gr.update(visible=True),
            previous_history
        )

    return (
        "Invalid email or password.",
        None,
        gr.update(),
        gr.update(),
        []
    )


# ---------------- PDF UPLOAD ----------------

def upload_pdf(file_path, user):

    if not user:
        return "Please log in first."

    if file_path is None:
        return "Please upload a PDF first."

    try:

        pages = extract_text_from_pdf(file_path)

        if not pages:
            return "No text found in this PDF."

        chunks = split_text_into_chunks(pages)

        embeddings = embedding_manager.generate_embeddings(
            [chunk["text"] for chunk in chunks]
        )

        # Get the logged-in user's QA engine
        user_engine = get_qa_engine(
            user["id"]
        )

        # Store documents in the user's collection
        user_engine.vector_store.add_documents(
            chunks,
            embeddings
        )

        return (
            f"Successfully indexed: {Path(file_path).name}\n"
            f"Pages processed: {len(pages)}\n"
            f"Text chunks stored: {len(chunks)}"
        )

    except Exception as error:

        return f"PDF processing failed: {error}"


# ---------------- CHAT FUNCTION ----------------

def chat_with_nexis(message, history, user):

    history = history or []

    if not user:
        return history, ""

    if not message or not message.strip():
        return history, ""

    try:

        user_id = user["id"]

        # Retrieve this user's saved conversation
        saved_history = get_chat_history(user_id)

        # Get the user's QA engine
        user_engine = get_qa_engine(user_id)

        # Generate an answer using conversation context
        answer = user_engine.answer_question(
            message,
            chat_history=saved_history
        )

        # Save the user's question
        save_message(
            user_id,
            "user",
            message
        )

        # Save the AI response
        save_message(
            user_id,
            "assistant",
            answer
        )

    except Exception as error:

        answer = f"Error generating answer: {error}"

    # Update the visible conversation
    history.append({
        "role": "user",
        "content": message
    })

    history.append({
        "role": "assistant",
        "content": answer
    })

    return history, ""


# ---------------- NEW CHAT ----------------

def start_new_chat():
    """Clear the current chat window without deleting saved history."""

    return [], ""


# ---------------- CLEAR CHAT HISTORY ----------------

def clear_user_chat(user, confirmed, history):

    history = history or []

    if not user:
        return (
            history,
            "Please log in first.",
            False
        )

    if not confirmed:
        return (
            history,
            "Please tick the confirmation checkbox first.",
            False
        )

    clear_chat_history(user["id"])

    return (
        [],
        "Your chat history has been permanently deleted.",
        False
    )


# ---------------- LOGOUT ----------------

def logout():

    return (
        None,
        [],
        gr.update(visible=True),
        gr.update(visible=False),
        "You have logged out successfully."
    )


# ---------------- MAIN INTERFACE ----------------

with gr.Blocks(
    title="NEXIS AI - Intelligent Knowledge Assistant",
    theme=gr.themes.Soft()
) as demo:

    session_user = gr.State(None)

    gr.Markdown("# NEXIS AI")

    gr.Markdown(
        "### Intelligent Education & Technical Knowledge Assistant"
    )

    # ---------------- AUTHENTICATION SECTION ----------------

    with gr.Column(visible=True) as auth_section:

        with gr.Tabs():

            # Registration tab

            with gr.Tab("Register"):

                reg_username = gr.Textbox(
                    label="Username"
                )

                reg_email = gr.Textbox(
                    label="Email"
                )

                reg_password = gr.Textbox(
                    label="Password",
                    type="password"
                )

                reg_button = gr.Button(
                    "Create Account",
                    variant="primary"
                )

                reg_status = gr.Textbox(
                    label="Registration Status",
                    interactive=False
                )

                reg_button.click(
                    register,
                    inputs=[
                        reg_username,
                        reg_email,
                        reg_password
                    ],
                    outputs=reg_status
                )

            # Login tab

            with gr.Tab("Login"):

                login_email = gr.Textbox(
                    label="Email"
                )

                login_password = gr.Textbox(
                    label="Password",
                    type="password"
                )

                login_button = gr.Button(
                    "Login",
                    variant="primary"
                )

                login_status = gr.Textbox(
                    label="Login Status",
                    interactive=False
                )

    # ---------------- CHAT SECTION ----------------

    with gr.Column(visible=False) as chat_section:

        gr.Markdown("## Welcome to NEXIS AI")

        gr.Markdown(
            "Upload your PDF document and ask questions about its content."
        )

        # PDF upload

        pdf_file = gr.File(
            label="Upload PDF Document",
            file_types=[".pdf"],
            type="filepath"
        )

        upload_button = gr.Button(
            "Process PDF",
            variant="primary"
        )

        upload_status = gr.Textbox(
            label="Document Status",
            interactive=False
        )

        # Chatbot

        chatbot = gr.Chatbot(
            label="NEXIS AI Chat",
            height=450
        )

        message = gr.Textbox(
            label="Ask NEXIS AI",
            placeholder="Type your question here..."
        )

        send_button = gr.Button(
            "Send",
            variant="primary"
        )

        # New Chat button

        new_chat_button = gr.Button(
            "New Chat",
            variant="secondary"
        )

        # Clear Chat History button

        clear_history_button = gr.Button(
            "Clear Chat History",
            variant="stop"
        )

        confirm_clear = gr.Checkbox(
            label="I confirm that I want to permanently delete my chat history.",
            value=False
        )

        # Logout

        logout_button = gr.Button(
            "Logout",
            variant="stop"
        )

        logout_status = gr.Textbox(
            label="Account Status",
            interactive=False
        )

    # ---------------- LOGIN EVENT ----------------

    login_button.click(
        authenticate,
        inputs=[
            login_email,
            login_password
        ],
        outputs=[
            login_status,
            session_user,
            auth_section,
            chat_section,
            chatbot
        ]
    )

    # ---------------- PDF UPLOAD EVENT ----------------

    upload_button.click(
        upload_pdf,
        inputs=[
            pdf_file,
            session_user
        ],
        outputs=upload_status
    )

    # ---------------- CHAT EVENTS ----------------

    message.submit(
        chat_with_nexis,
        inputs=[
            message,
            chatbot,
            session_user
        ],
        outputs=[
            chatbot,
            message
        ]
    )

    send_button.click(
        chat_with_nexis,
        inputs=[
            message,
            chatbot,
            session_user
        ],
        outputs=[
            chatbot,
            message
        ]
    )

    # ---------------- NEW CHAT EVENT ----------------

    new_chat_button.click(
        start_new_chat,
        inputs=[],
        outputs=[
            chatbot,
            message
        ]
    )

    # ---------------- CLEAR HISTORY EVENT ----------------

    clear_history_button.click(
        clear_user_chat,
        inputs=[
            session_user,
            confirm_clear,
            chatbot
        ],
        outputs=[
            chatbot,
            logout_status,
            confirm_clear
        ]
    )

    # ---------------- LOGOUT EVENT ----------------

    logout_button.click(
        logout,
        inputs=[],
        outputs=[
            session_user,
            chatbot,
            auth_section,
            chat_section,
            logout_status
        ]
    )


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":

    demo.launch()
