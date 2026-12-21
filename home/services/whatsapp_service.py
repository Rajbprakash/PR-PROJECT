import requests

from django.conf import settings


def send_order_bill(order):

    if not order.whatsapp_consent:
        return False

    token = settings.WHATSAPP_ACCESS_TOKEN
    phone_id = settings.WHATSAPP_PHONE_NUMBER_ID
    api_version = settings.WHATSAPP_API_VERSION

    if not token or not phone_id:
        return False

    url = (
        f"https://graph.facebook.com/"
        f"{api_version}/{phone_id}/messages"
    )

    products = ", ".join(
        [
            f"{item.product_name} x {item.quantity}"
            for item in order.items.all()
        ]
    )

    # Approved WhatsApp template must contain
    # four body placeholders in this order.

    payload = {
        "messaging_product": "whatsapp",
        "to": order.mobile_number,
        "type": "template",
        "template": {
            "name": settings.WHATSAPP_TEMPLATE_NAME,
            "language": {
                "code": "en"
            },
            "components": [
                {
                    "type": "body",
                    "parameters": [
                        {
                            "type": "text",
                            "text": str(order.id)
                        },
                        {
                            "type": "text",
                            "text": order.customer_name
                        },
                        {
                            "type": "text",
                            "text": products[:900]
                        },
                        {
                            "type": "text",
                            "text": str(order.total_amount)
                        }
                    ]
                }
            ]
        }
    }

    response = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        },
        json=payload,
        timeout=30
    )

    response.raise_for_status()

    result = response.json()

    message_id = (
        result.get("messages", [{}])[0].get("id")
    )

    order.whatsapp_message_id = message_id
    order.whatsapp_sent = bool(message_id)
    order.save(
        update_fields=[
            "whatsapp_message_id",
            "whatsapp_sent"
        ]
    )

    return bool(message_id)