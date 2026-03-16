import os
from dotenv import load_dotenv
from gigachat import GigaChat

load_dotenv()

with GigaChat(
    credentials=os.getenv("GIGACHAT_API_KEY"),
    verify_ssl_certs=False,
) as giga:
    response = giga.chat("Какая самая известная цитата была у Рене Декарта?")
    print(response.choices[0].message.content)
