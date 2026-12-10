
import os
import requests


def send_whatsapp_template(to, template_name="hello_world"):
    """
    Send a WhatsApp template message using Meta Cloud API.

    'to' must include country code, for example 91XXXXXXXXXX.
    """

    access_token = os.getenv("WHATSAPP_ACCESS_TOKEN")
    phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
    api_version = os.getenv("WHATSAPP_API_VERSION")

    if not all([access_token, phone_number_id, api_version]):
        raise ValueError("WhatsApp environment variables are missing")

    url = (
        f"https://graph.facebook.com/"
        f"{api_version}/{phone_number_id}/messages"
    )

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": str(to).replace("+", "").replace(" ", ""),
        "type": "template",
        "template": {
            "name": template_name,
            "language": {
                "code": "en_US"
            }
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
