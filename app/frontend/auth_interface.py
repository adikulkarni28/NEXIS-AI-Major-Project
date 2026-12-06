
import gradio as gr
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT))

from security.authentication import hash_password, login_user
from database.user_database import (
    create_users_table,
    register_user
)


# Initialize user database
create_users_table()


def register(username, email, password):
    """Register a new NEXIS AI user."""

    if not username.strip() or not email.strip() or not password:
        return "Please fill in all fields."

    if len(password) < 8:
        return "Password must contain at least 8 characters."

    password_hash = hash_password(password)

    success = register_user(
        username,
        email,
        password_hash
    )

    if success:
        return "Registration successful! You can now log in."

    return "This email is already registered."


def login(email, password):
    """Log in an existing user."""

    if not email.strip() or not password:
        return "Please enter your email and password.", None

    user = login_user(email, password)

    if user:
        return f"Welcome to NEXIS AI, {user['username']}!", user

    return "Invalid email or password.", None


def logout():
    return "You have logged out successfully.", None


with gr.Blocks(
    title="NEXIS AI – User Authentication"
) as demo:

    gr.Markdown("# NEXIS AI")
    gr.Markdown("### Intelligent Education & Technical Knowledge Assistant")

    with gr.Tab("Register"):
        username_input = gr.Textbox(label="Username")
        register_email = gr.Textbox(label="Email")
        register_password = gr.Textbox(
            label="Password",
            type="password"
        )

        register_button = gr.Button(
            "Create Account",
            variant="primary"
        )

        register_status = gr.Textbox(
            label="Registration Status",
            interactive=False
        )

        register_button.click(
            register,
            inputs=[
                username_input,
                register_email,
                register_password
            ],
            outputs=register_status
        )

    with gr.Tab("Login"):
        login_email = gr.Textbox(label="Email")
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

        session_state = gr.State(None)

        login_button.click(
            login,
            inputs=[login_email, login_password],
            outputs=[login_status, session_state]
        )

        logout_button = gr.Button("Logout")

        logout_button.click(
            logout,
            outputs=[login_status, session_state]
        )


if __name__ == "__main__":
    demo.launch()
