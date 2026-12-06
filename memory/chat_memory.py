
class ChatMemory:
    """Store and manage conversation history."""

    def __init__(self, max_messages=10):
        self.max_messages = max_messages
        self.messages = []

    def add_message(self, role, content):
        """Save a user or assistant message."""

        self.messages.append({
            "role": role,
            "content": content
        })

        # Keep only the latest messages
        self.messages = self.messages[-self.max_messages:]

    def get_history(self):
        """Return the conversation history."""

        return self.messages

    def get_context(self):
        """Convert conversation history into text."""

        history = ""

        for message in self.messages:
            history += (
                f"{message['role'].capitalize()}: "
                f"{message['content']}\n"
            )

        return history

    def clear(self):
        """Clear conversation history."""

        self.messages = []
