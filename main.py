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

    # === 2. Тот же запрос С ограничениями (stop sequence) ===
    # Демонстрация на том же вопросе:
    # - Явное описание формата ответа (JSON)
    # - Ограничение длины через max_tokens
    # - Stop sequence: модель прекращает генерацию при выводе маркера "}"
    #   (т.е. как только JSON-объект закрыт, генерация останавливается)
    print("\n" + "=" * 50)
    print("ЗАПРОС С ОГРАНИЧЕНИЯМИ (stop sequence)")
    print("=" * 50)

    controlled_chat = Chat(
        messages=[
            Messages(
                role=MessagesRole.SYSTEM,
                content=(
                    "Отвечай строго в формате JSON и ничего кроме него:\n"
                    '{"ответ": "<краткий ответ>", "источник": "<откуда информация>"}\n'
                    "Не добавляй текст до или после JSON."
                ),
            ),
            Messages(
                role=MessagesRole.USER,
                content=QUESTION,
            ),
        ],
        max_tokens=200,
        additional_fields={"stop": ["}"]},
    )

    response_controlled = giga.chat(controlled_chat)
    # Добавляем "}" обратно, т.к. stop sequence обрезает его из ответа
    raw = response_controlled.choices[0].message.content
    if not raw.rstrip().endswith("}"):
        raw = raw + "}"
    print(raw)
