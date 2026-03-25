import os
import sys

os.environ.setdefault("PYTHONIOENCODING", "utf-8")

from dotenv import load_dotenv
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

load_dotenv()

API_KEY = os.getenv("GIGACHAT_API_KEY")


class Agent:
    """Simple conversational agent backed by GigaChat LLM."""

    def __init__(self, api_key: str, model: str = "GigaChat"):
        self._api_key = api_key
        self._model = model
        self._history: list[Messages] = [
            Messages(
                role=MessagesRole.SYSTEM,
                content=(
                    "Ты — эксперт в области русской литературы, филолог и лингвист. "
                    "Отвечай только на вопросы, связанные с русской литературой, "
                    "языкознанием и филологией. Если вопрос не относится к этим темам, "
                    "вежливо сообщи, что это вне твоей компетенции. "
                    "Отвечай точно, без выдумок — если не знаешь ответа, скажи об этом."
                ),
            )
        ]

    def ask(self, user_input: str) -> str:
        """Send user message to LLM and return the assistant's reply."""
        self._history.append(
            Messages(role=MessagesRole.USER, content=user_input)
        )

        with GigaChat(
            credentials=self._api_key,
            model=self._model,
            verify_ssl_certs=False,
        ) as client:
            payload = Chat(
                model=self._model,
                messages=self._history,
            )
            response = client.chat(payload)

        reply = response.choices[0].message.content or ""

        self._history.append(
            Messages(role=MessagesRole.ASSISTANT, content=reply)
        )

        return reply


def safe_input(prompt: str) -> str:
    """Read input as raw bytes, decode as UTF-8."""
    sys.stdout.write(prompt)
    sys.stdout.flush()
    raw = sys.stdin.buffer.readline()
    if not raw:
        raise EOFError
    return raw.decode("utf-8", errors="replace").strip()


def main():
    if not API_KEY:
        print("ERROR: GIGACHAT_API_KEY not found.")
        print("Add your key to .env:  GIGACHAT_API_KEY=your_key_here")
        return

    agent = Agent(api_key=API_KEY)

    print("GigaChat Agent (напишите 'выход' для завершения)")
    print("-" * 40)

    while True:
        try:
            user_input = safe_input("\nYou: ")
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("выход", "стоп", "конец"):
            print("Bye!")
            break

        try:
            reply = agent.ask(user_input)
            print(f"\nAgent: {reply}")
        except Exception as e:
            print(f"\nError: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
