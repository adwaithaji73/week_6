"""
memory.py
---------

JOB OF THIS FILE:

Remember conversation history.

Large Language Models are stateless.
That means every time we ask a question,
the model forgets everything that happened before.

Therefore we store conversation history ourselves.

Think of this class as a notebook.

Example:

User: Hi
Assistant: Hello
User: What is Python?

All of this gets stored in the notebook.

When the notebook becomes too large,
we throw away the oldest messages.
"""


class ConversationMemory:

    def __init__(self, max_messages: int = 8):

        # Maximum number of messages to remember
        self.max_messages = max_messages

        # Store conversation messages here
        self.messages = []

    def add_user(self, text: str):

        # Add a user message
        self.messages.append(
            {
                "role": "user",
                "content": text
            }
        )

        self._trim()

    def add_assistant(self, text: str):

        # Add an assistant message
        self.messages.append(
            {
                "role": "assistant",
                "content": text
            }
        )

        self._trim()

    def _trim(self):

        # If notebook is full,
        # keep only the newest messages
        if len(self.messages) > self.max_messages:

            self.messages = self.messages[
                -self.max_messages:
            ]

    def to_text(self):

        # No history
        if not self.messages:
            return "No previous conversation."

        # Convert memory to text
        return "\n".join(

            f"{m['role'].title()}: {m['content']}"

            for m in self.messages
        )