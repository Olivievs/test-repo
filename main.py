import os
import time
from dotenv import load_dotenv
from gigachat import GigaChat

load_dotenv()

# ============================================================
#  Вставьте ваш GigaChat API ключ в файл .env:
#  GIGACHAT_API_KEY=ваш_ключ
# ============================================================
API_KEY = os.getenv("GIGACHAT_API_KEY")

MODELS = {
    "lite": {
        "id": "GigaChat",
        "name": "GigaChat Lite",
    },
    "pro": {
        "id": "GigaChat-Pro",
        "name": "GigaChat Pro",
    },
    "max": {
        "id": "GigaChat-Max",
        "name": "GigaChat Max",
    },
}

PROMPT = "Какие три закона термодинамики? Объясни кратко."
MAX_TOKENS = 300


def query_model(model_id, prompt, max_tokens=MAX_TOKENS):
    """Send a request to GigaChat API."""
    with GigaChat(
        credentials=API_KEY,
        model=model_id,
        verify_ssl_certs=False,
    ) as client:
        start = time.time()
        response = client.chat(prompt)
        elapsed = time.time() - start

    text = response.choices[0].message.content or ""
    usage = response.usage
    tokens_in = usage.prompt_tokens if usage else 0
    tokens_out = usage.completion_tokens if usage else 0

    return {
        "text": text,
        "time_sec": round(elapsed, 2),
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "tokens_total": tokens_in + tokens_out,
    }


def main():
    if not API_KEY:
        print("ERROR: GIGACHAT_API_KEY not found.")
        print("Add your key to .env file:")
        print("  GIGACHAT_API_KEY=your_key_here")
        return

    print(f"Prompt: {PROMPT}\n")

    results = {}

    for tier, model in MODELS.items():
        print(f"Querying {model['name']}...", end=" ", flush=True)
        try:
            result = query_model(model["id"], PROMPT)
            results[tier] = result
            print(f"done in {result['time_sec']}s")
        except Exception as e:
            print(f"error: {type(e).__name__}: {e}")
            results[tier] = {
                "text": f"[Error: {e}]",
                "time_sec": 0,
                "tokens_in": 0,
                "tokens_out": 0,
                "tokens_total": 0,
            }

    # === Markdown table ===
    print("\n" + "=" * 70)
    print("COMPARISON TABLE")
    print("=" * 70 + "\n")

    header = "| Metric | " + " | ".join(
        MODELS[t]["name"] for t in MODELS
    ) + " |"

    separator = "|" + "|".join(["---"] * (len(MODELS) + 1)) + "|"

    rows = [
        "| Tier | " + " | ".join(t.capitalize() for t in MODELS) + " |",
        "| Model ID | " + " | ".join(MODELS[t]["id"] for t in MODELS) + " |",
        "| Response time | " + " | ".join(
            f"{results[t]['time_sec']}s" for t in MODELS
        ) + " |",
        "| Prompt tokens | " + " | ".join(
            str(results[t]["tokens_in"]) for t in MODELS
        ) + " |",
        "| Completion tokens | " + " | ".join(
            str(results[t]["tokens_out"]) for t in MODELS
        ) + " |",
        "| Total tokens | " + " | ".join(
            str(results[t]["tokens_total"]) for t in MODELS
        ) + " |",
    ]

    print(header)
    print(separator)
    for row in rows:
        print(row)

    # === Answers ===
    print("\n" + "=" * 70)
    print("MODEL ANSWERS")
    print("=" * 70)

    for tier, model in MODELS.items():
        print(f"\n### {model['name']} — {tier}")
        print("-" * 40)
        print(results[tier]["text"][:1000])

    # === Detailed comparison ===
    print("\n" + "=" * 70)
    print("DETAILED COMPARISON")
    print("=" * 70)

    # --- Speed ---
    print("\n--- SPEED ---")
    times = {t: results[t]["time_sec"] for t in MODELS}
    fastest = min(times, key=times.get)
    slowest = max(times, key=times.get)
    for t in MODELS:
        label = ""
        if t == fastest:
            label = " << fastest"
        elif t == slowest:
            label = " << slowest"
        print(f"  {MODELS[t]['name']}: {times[t]}s{label}")
    if times[slowest] > 0:
        ratio = round(times[slowest] / times[fastest], 1)
        print(f"\n  {MODELS[slowest]['name']} slower than {MODELS[fastest]['name']} by {ratio}x")

    # --- Resource consumption (tokens) ---
    print("\n--- RESOURCE CONSUMPTION (tokens) ---")
    totals = {t: results[t]["tokens_total"] for t in MODELS}
    min_tok = min(totals, key=totals.get)
    max_tok = max(totals, key=totals.get)
    for t in MODELS:
        r = results[t]
        label = ""
        if t == min_tok:
            label = " << most efficient"
        elif t == max_tok:
            label = " << most expensive"
        print(f"  {MODELS[t]['name']}: {r['tokens_in']} in + {r['tokens_out']} out = {r['tokens_total']} total{label}")
    if totals[min_tok] > 0:
        diff = totals[max_tok] - totals[min_tok]
        pct = round(diff / totals[min_tok] * 100, 1)
        print(f"\n  {MODELS[max_tok]['name']} used {diff} more tokens ({pct}%) than {MODELS[min_tok]['name']}")

    # --- Answer quality ---
    print("\n--- ANSWER QUALITY ---")
    for t in MODELS:
        text = results[t]["text"]
        word_count = len(text.split())
        has_formula = "$$" in text or "$" in text
        has_structure = "###" in text or "##" in text or "**" in text
        has_examples = any(w in text.lower() for w in ["например", "пример", "example"])

        print(f"\n  {MODELS[t]['name']}:")
        print(f"    - Words: {word_count}")
        print(f"    - Structured (headers/bold): {'yes' if has_structure else 'no'}")
        print(f"    - Contains formulas: {'yes' if has_formula else 'no'}")
        print(f"    - Contains examples: {'yes' if has_examples else 'no'}")

    # --- Overall ---
    print("\n--- OVERALL ---")
    print(f"  Best speed:      {MODELS[fastest]['name']} ({times[fastest]}s)")
    print(f"  Best efficiency:  {MODELS[min_tok]['name']} ({totals[min_tok]} tokens)")
    print(f"  Most detailed:   {MODELS[max_tok]['name']} ({totals[max_tok]} tokens)")


if __name__ == "__main__":
    main()
