import os
from dotenv import load_dotenv
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

load_dotenv()

QUESTION = input("Введите ваш вопрос: ")

with GigaChat(
    credentials=os.getenv("GIGACHAT_API_KEY"),
    verify_ssl_certs=False,
) as giga:

    # === 1. Запрос БЕЗ ограничений ===
    print("=" * 50)
    print("ЗАПРОС БЕЗ ОГРАНИЧЕНИЙ")
    print("=" * 50)

    response_free = giga.chat(QUESTION)
    print(response_free.choices[0].message.content)

    # === 2. Запрос С ограничениями ===
    print("\n" + "=" * 50)
    print("ЗАПРОС С ОГРАНИЧЕНИЯМИ")
    print("=" * 50)

    controlled_chat = Chat(
        messages=[
            # Явное описание формата ответа (системное сообщение)
            Messages(
                role=MessagesRole.SYSTEM,
                content=(
                    "Отвечай строго в формате:\n"
                    "Имя: <имя>\n"
                    "Дата: <дата>\n"
                    "Факт: <один короткий факт>\n"
                    "Ответ должен быть не длиннее 3 строк."
                ),
            ),
            # Тот же вопрос
            Messages(
                role=MessagesRole.USER,
                content=QUESTION,
            ),
        ],
        # Ограничение на длину ответа через API
        max_tokens=100,
        # Условие завершения ответа (stop sequence) через API
        additional_fields={"stop": ["END", "КОНЕЦ"]},
    )

    response_controlled = giga.chat(controlled_chat)
    print(response_controlled.choices[0].message.content)
