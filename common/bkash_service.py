import random

import requests
from decouple import config


def bkash_generate_token():
    url = config("bkash_grant_token_url")
    payload = {
        "app_key": config("bkash_api_key"),
        "app_secret": config("bkash_app_secret_key")
    }
    headers = {
        "Content-type": "application/json",
        "Accept": "application/json",
        "username": config("bkash_username"),
        "password": config("bkash_password")
    }

    response = requests.post(url=url, json=payload, headers=headers)

    if response.status_code == 200:
        try:
            # Parse the response as JSON
            response_data = response.json()
            # Print the 'id_token' from the response
            id_token = response_data.get('id_token')
            if id_token:
                return id_token
            else:
                print("ID token not found in the response")
        except ValueError:
            # Handle the case where the response isn't JSON
            print("Response is not in JSON format")
            print(response.json)
    else:
        print(f"Error: {response.status_code}")
        print(response.json)

def bkash_create_payment(token, amount, callback_url):
    url = config("bkash_create_url")

    payload = {
        "mode": "0000",
        "payerReference": "YV Volunnter",
        "callbackURL": callback_url,
        "amount": str(amount),
        "currency": "BDT",
        "intent": "sale",
        "merchantInvoiceNumber": (
            "YV" + str(random.randint(1, 100000))
        ),
    }
    #print("Payload for bKash create payment:", payload)

    headers = {
        "Content-type": "application/json",
        "Accept": "application/json",
        "Authorization": token,
        "X-App-Key": config("bkash_api_key"),
    }
    #print("Headers for bKash create payment:", headers)

    response = requests.post(
        url=url,
        json=payload,
        headers=headers,
    )

    if response:
        return response.json()

    return None


def bkash_execute_payment(token, payment_id):
    url = config("bkash_execute_url")

    payload = {
        "paymentId": payment_id,
    }

    headers = {
        "Accept": "application/json",
        "Authorization": token,
        "x-app-key": config("bkash_api_key"),
    }


    response = requests.post(
        url=url,
        json=payload,
        headers=headers,
        timeout=60,
    )
    print("Response from bKash execute payment:", response.json())

    if response:
        return response.json()