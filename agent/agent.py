from agent.memory import ConversationMemory
from agent.prompts import ROUTER_SYSTEM_PROMPT
from agent.tools import (
    answer_directly,
    llm_chat,
    search_local_docs,
    summarize,
)


class ResearchAssistantAgent:
    def __init__(self):
        self.memory = ConversationMemory()

    def decide_action(self, question: str) -> str:
        history = self.memory.to_text()

        prompt = f"""
Conversation History:
{history}

Question:
{question}

Return exactly one:

ANSWER_DIRECTLY
SEARCH_LOCAL_DOCS
SEARCH_THEN_SUMMARIZE
"""

        decision = llm_chat(
            ROUTER_SYSTEM_PROMPT,
            prompt,
            temperature=0,
        )

        decision = decision.strip().upper()

        print("\n[DEBUG] ROUTER OUTPUT:", decision)

        if "SEARCH_THEN_SUMMARIZE" in decision:
            return "SEARCH_THEN_SUMMARIZE"

        if "SEARCH_LOCAL_DOCS" in decision:
            return "SEARCH_LOCAL_DOCS"

        return "ANSWER_DIRECTLY"

    def chat(self, question: str) -> str:
        self.memory.add_user(question)

        action = self.decide_action(question)

        print("[DEBUG] ACTION:", action)

        if action == "ANSWER_DIRECTLY":
            answer = answer_directly(
                question,
                history=self.memory.to_text(),
            )

        elif action == "SEARCH_LOCAL_DOCS":
            docs = search_local_docs(question)

            print("\n[DEBUG] DOCUMENTS FOUND:")
            print(docs[:500])

            answer = answer_directly(
                question,
                context=docs,
                history=self.memory.to_text(),
            )

        else:
            docs = search_local_docs(question)

            print("\n[DEBUG] DOCUMENTS FOUND:")
            print(docs[:500])

            summary = summarize(docs)

            print("\n[DEBUG] SUMMARY:")
            print(summary)

            answer = answer_directly(
                question,
                context=summary,
                history=self.memory.to_text(),
            )

        self.memory.add_assistant(answer)

        return answer