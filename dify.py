import requests

import config


def ask_dify(query, user_id, conversation_id=None):
    url = f"{config.DIFY_URL}/workflows/run"
    headers = {
        "Authorization": f"Bearer {config.DIFY_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "inputs": {"info": query},
        "response_mode": "blocking",
        "user": str(user_id)
    }

    response = requests.post(url, json=payload, headers=headers)
    result = response.json()


    if result.get("data", {}).get("status") == "succeeded":
        return result.get("data", {}).get("outputs", {}).get("text", "Жооп бош.")


    elif result.get("data", {}).get("status") == "failed":
        error_msg = result.get("data", {}).get("error", "Белгисиз ката.")
        return f"AI кызматында ката кетти: {error_msg}"

    return "AI жооп берген жок."