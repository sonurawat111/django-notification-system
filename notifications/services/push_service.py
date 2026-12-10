
import os
import requests

def send_push_notification(subscription_id, title, message):

    app_id = os.getenv("ONESIGNAL_APP_ID")
    api_key = os.getenv("ONESIGNAL_REST_API_KEY")

    if not app_id or not api_key:
        raise ValueError("OneSignal credentials are missing")

    url = "https://api.onesignal.com/notifications"

    headers = {
        "Authorization": f"Key {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {
        "app_id": app_id,
        "include_subscription_ids": [subscription_id],
        "headings": {
            "en": title
        },
        "contents": {
            "en": message
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=20
    )

    response.raise_for_status()

    return response.json()