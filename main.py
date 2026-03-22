import os
from dotenv import load_dotenv
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

load_dotenv()

TASK = "Назови 5 необычных применений канцелярской скрепки."

TEMPERATURES = [0, 0.7, 1.2]
RUNS_PER_TEMP = 3


def send(giga, messages, temperature, max_tokens=300):
    chat = Chat(
        messages=messages,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return giga.chat(chat).choices[0].message.content


with GigaChat(
    credentials=os.getenv("GIGACHAT_API_KEY"),
    verify_ssl_certs=False,
) as giga:

    print("ЗАДАЧА:")
    print(TASK)

    answers = {}

    for temp in TEMPERATURES:
        print(f"\n{'=' * 60}")
        print(f"ТЕМПЕРАТУРА: {temp}")
        print("=" * 60)

        runs = []
        for i in range(1, RUNS_PER_TEMP + 1):
            answer = send(
                giga,
                [Messages(role=MessagesRole.USER, content=TASK)],
                temperature=temp,
            )
            runs.append(answer)
            print(f"\n--- Запуск {i} ---")
            print(answer)

        answers[temp] = runs

    # === Сравнение результатов ===
    print(f"\n{'=' * 60}")
    print("СРАВНЕНИЕ РЕЗУЛЬТАТОВ")
    print("=" * 60)

    comparison_parts = []
    for temp in TEMPERATURES:
        part = f"Температура {temp}:\n"
        for i, run in enumerate(answers[temp], 1):
            part += f"  Запуск {i}: {run}\n"
        comparison_parts.append(part)

    comparison_prompt = (
        "Ты — эксперт по настройке языковых моделей. "
        "Перед тобой результаты одного и того же запроса, выполненного "
        "с разными значениями temperature (0, 0.7, 1.2), "
        f"по {RUNS_PER_TEMP} запуска на каждую.\n\n"
        f"Запрос: {TASK}\n\n"
        + "\n".join(comparison_parts)
        + "\n"
        "Проанализируй результаты по трём критериям:\n"
        "1. Точность — насколько предложенные применения реалистичны и осмысленны\n"
        "2. Креативность — насколько необычны и оригинальны идеи\n"
        "3. Разнообразие — насколько отличаются ответы между запусками "
        "при одной и той же температуре (повторяются ли идеи дословно или каждый раз новые)\n\n"
        "Затем сформулируй выводы: для каких задач лучше подходит каждая "
        "настройка температуры. Ответ структурируй по разделам."
    )

    comparison = send(
        giga,
        [Messages(role=MessagesRole.USER, content=comparison_prompt)],
        temperature=0,
        max_tokens=1000,
    )
    print(comparison)
