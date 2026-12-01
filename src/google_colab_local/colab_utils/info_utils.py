import requests
from ..constants import GOOGLE_COLAB_API_URL, SUBSCRIPTION_API


def get_subscription(session, url=GOOGLE_COLAB_API_URL, api_route=SUBSCRIPTION_API):
    headers = {
        "Authorization": f"Bearer {session["access_token"]}",
        "Accept": "application/json",
    }
    full_url = f"{url}/{api_route}"
    response = requests.get(full_url, headers=headers)
    return response.json()["tier"]