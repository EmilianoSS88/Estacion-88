import requests
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID

def send_telegram_alert(message: str, chat_id: str|int|None = TELEGRAM_CHAT_ID, parse_mode: str|None = None) -> bool:
    """"""

    if not TELEGRAM_TOKEN or not chat_id:
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"

    payload = {'chat_id':chat_id, 'text':message}

    if not parse_mode is None:

        payload['parse_mode'] = parse_mode