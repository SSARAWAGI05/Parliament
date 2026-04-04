import requests
import time

# 🔗 PUT YOUR 4 KEEP-ALIVE URLS HERE
URLS = [
    "https://effable-telegrammatic-ivette.ngrok-free.dev/keep_active",
    "https://julienne-unslipping-apolonia.ngrok-free.dev/keep_active",
    "https://rio-linking-rated-yours.trycloudflare.com/keep_active",
    "https://emmalynn-nonvituperative-milania.ngrok-free.dev/keep_active",
]

while True:
    for url in URLS:
        try:
            r = requests.get(url)
            print(f"{url} → {r.status_code}")
        except Exception as e:
            print(f"{url} → ERROR: {e}")

    print("---- all notebooks pinged ----\n")

    time.sleep(600)  # ⏱️ 10 minutes