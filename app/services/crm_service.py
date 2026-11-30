import requests

HUBSPOT_CONTACTS_URL = (
    "https://api.hubapi.com/crm/v3/objects/contacts"
)

def fetch_hubspot_contacts(access_token: str):
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    params = {
        "limit": 100,
        "properties": ( "firstname,lastname,email,phone" "company,industry,website")
    }

    contacts = []

    while True:
        response = requests.get(HUBSPOT_CONTACTS_URL, headers=headers, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        contacts.extend(data.get("results", []))

        paging = data.get("paging", {}).get("next")

        if not paging:
            break

        params["after"] = paging["after"]
    return contacts


def convert_contact(contact):
    properties = contact.get("properties", {})

    first_name = properties.get("firstname", "")
    last_name = properties.get("lastname", "")

    contact_person = (
        f"{first_name} {last_name}"
    ).strip()

    return {
        "company_name": properties.get("company", ""),
        "industry": properties.get("industry", ""),
        "contact_person": contact_person,
        "email": properties.get("email", ""),
        "phone": properties.get("phone", ""),
        "website": properties.get("website", ""),
        "status": properties.get("status", "New")
    }