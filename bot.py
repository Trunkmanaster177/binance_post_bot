import requests
from bs4 import BeautifulSoup
import os
import re

TV_URL = "https://in.tradingview.com/u/CryptoPatel/"

BINANCE_API_KEY = os.getenv("BINANCE_API_KEY")

def get_latest_post():
    r = requests.get(TV_URL)
    soup = BeautifulSoup(r.text, "html.parser")

    posts = soup.find_all("a", href=True)

    for p in posts:
        if "/chart/" in p["href"] or "/ideas/" in p["href"]:
            link = "https://in.tradingview.com" + p["href"]
            return link

    return None


def read_last():
    try:
        with open("last_post.txt", "r") as f:
            return f.read().strip()
    except:
        return ""


def save_last(link):
    with open("last_post.txt", "w") as f:
        f.write(link)


def fetch_post_content(link):
    r = requests.get(link)
    soup = BeautifulSoup(r.text, "html.parser")

    text = soup.get_text()
    return text[:500]


def format_coins(text):
    coins = ["BTC","ETH","SOL","BNB","XRP","ADA","DOGE","MATIC","AVAX","LINK"]

    for coin in coins:
        text = re.sub(rf"\b{coin}\b", f"${coin}", text)

    return text


def rewrite(text):
    text = format_coins(text)

    return f"""📊 Crypto Market Insight

{text}

Follow for more updates 🚀
#crypto #trading
"""


def post_binance(content):

    url = "https://api.binance.com/sapi/v1/square/post"

    headers = {
        "X-MBX-APIKEY": BINANCE_API_KEY
    }

    data = {
        "content": content
    }

    requests.post(url, json=data, headers=headers)


def main():

    latest = get_latest_post()
    last = read_last()

    if latest and latest != last:

        content = fetch_post_content(latest)
        content = rewrite(content)

        post_binance(content)
        save_last(latest)

        print("Posted to Binance Square")

    else:
        print("No new post")


main()
