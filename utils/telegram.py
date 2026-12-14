import requests
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID

def send_telegram_alert(message: str, chat_id: str|int|None = TELEGRAM_CHAT_ID, parse_mode: str|None = None) -> bool:
    """Send to telegram the alert in JSON format"""

    if not TELEGRAM_TOKEN or not chat_id:
        return False

    telegram_url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"

    payload = {'chat_id':chat_id, 'text':message}

    if parse_mode:

        payload['parse_mode'] = parse_mode

    try:
        # Send to telegram API the alert
        response = requests.post(telegram_url, json=payload, timeout=5)
        return response.status_code == 200
    
    except requests.RequestException:
        return False