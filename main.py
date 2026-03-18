import os
from dotenv import load_dotenv
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

load_dotenv()

TASK = (
    "В комнате за закрытой дверью находятся 3 лампочки. "
    "Перед дверью — 3 выключателя, каждый управляет одной лампочкой. "
    "Зайти в комнату можно только один раз. "
    "Как определить, какой выключатель к какой лампочке относится?"
)


def send(giga, messages, max_tokens=500):
    chat = Chat(messages=messages, max_tokens=max_tokens)
    return giga.chat(chat).choices[0].message.content


with GigaChat(
    credentials=os.getenv("GIGACHAT_API_KEY"),
    verify_ssl_certs=False,
) as giga:

    print("ЗАДАЧА:")
    print(TASK)

    # === 1. Прямой ответ без инструкций ===
    print("\n" + "=" * 60)
    print("СПОСОБ 1: Прямой ответ без инструкций")
    print("=" * 60)

    answer_1 = send(giga, [
        Messages(role=MessagesRole.USER, content=TASK),
    ])
    print(answer_1)

    # === 2. Пошаговое решение (Chain of Thought) ===
    print("\n" + "=" * 60)
    print("СПОСОБ 2: Решай пошагово (Chain of Thought)")
    print("=" * 60)

    answer_2 = send(giga, [
        Messages(
            role=MessagesRole.SYSTEM,
            content="Решай задачу пошагово. Нумеруй каждый шаг. В конце напиши итоговый ответ.",
        ),
        Messages(role=MessagesRole.USER, content=TASK),
    ])
    print(answer_2)

    # === 3. Модель сама составляет промпт, затем решает по нему ===
    print("\n" + "=" * 60)
    print("СПОСОБ 3: Модель сначала составляет промпт, затем решает")
    print("=" * 60)

    # Шаг 3а: просим модель составить промпт
    generated_prompt = send(giga, [
        Messages(
            role=MessagesRole.SYSTEM,
            content=(
                "Ты — эксперт по промпт-инжинирингу. "
                "Составь оптимальный промпт для решения задачи, которую даст пользователь. "
                "Выведи только текст промпта и ничего больше."
            ),
        ),
        Messages(role=MessagesRole.USER, content=TASK),
    ])
    print("Сгенерированный промпт:")
    print(generated_prompt)
    print("-" * 40)

    # Шаг 3б: решаем задачу по сгенерированному промпту
    answer_3 = send(giga, [
        Messages(role=MessagesRole.SYSTEM, content=generated_prompt),
        Messages(role=MessagesRole.USER, content=TASK),
    ])
    print("Ответ по сгенерированному промпту:")
    print(answer_3)

    # === 4. Группа экспертов ===
    print("\n" + "=" * 60)
    print("СПОСОБ 4: Группа экспертов (аналитик, инженер, критик)")
    print("=" * 60)

    experts = {
        "Аналитик": (
            "Ты — аналитик. Разбери задачу: выдели ключевые ограничения, "
            "входные данные и цель. Предложи логическое решение."
        ),
        "Инженер": (
            "Ты — инженер-практик. Предложи конкретный алгоритм действий "
            "для решения задачи. Опиши чёткую последовательность шагов."
        ),
        "Критик": (
            "Ты — критик. Найди слабые места и возможные ошибки в типичных "
            "решениях этой задачи. Предложи улучшение."
        ),
    }

    expert_answers = {}
    for role_name, system_prompt in experts.items():
        answer = send(giga, [
            Messages(role=MessagesRole.SYSTEM, content=system_prompt),
            Messages(role=MessagesRole.USER, content=TASK),
        ])
        expert_answers[role_name] = answer
        print(f"\n--- {role_name} ---")
        print(answer)

    # === Сравнение результатов ===
    print("\n" + "=" * 60)
    print("СРАВНЕНИЕ РЕЗУЛЬТАТОВ")
    print("=" * 60)

    comparison_prompt = (
        "Ты — судья. Перед тобой 4 решения одной логической задачи. "
        "Сравни их: отличаются ли ответы, какой способ дал наиболее точный "
        "и полный результат. Выдай краткий вердикт.\n\n"
        f"Задача: {TASK}\n\n"
        f"Решение 1 (прямой ответ):\n{answer_1}\n\n"
        f"Решение 2 (пошагово):\n{answer_2}\n\n"
        f"Решение 3 (по сгенерированному промпту):\n{answer_3}\n\n"
        f"Решение 4а (аналитик):\n{expert_answers['Аналитик']}\n"
        f"Решение 4б (инженер):\n{expert_answers['Инженер']}\n"
        f"Решение 4в (критик):\n{expert_answers['Критик']}\n"
    )

    comparison = send(giga, [
        Messages(role=MessagesRole.USER, content=comparison_prompt),
    ], max_tokens=700)
    print(comparison)
