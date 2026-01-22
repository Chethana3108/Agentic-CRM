import requests, time
from bs4 import BeautifulSoup
from typing import List, Dict

BASE_URL = "https://central.crm-doctor.com/crmsites/vaishnavitandelcrm510/"
LOGIN_URL = BASE_URL + "index.php"
LIST_API_URL = BASE_URL + "modules/Mobile/v1/listModuleRecords"

USERNAME = "vaishnavitandelcrm510"
PASSWORD = "123456"
ACCESS_TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ1c2VyaWQiOiI0NiJ9.-qFr9dbFAekc_h4cGMAYpddOXM_W_0P8uqpK8HbBS_s"
USER_ID = "46"

def crm_login() -> requests.Session:
    session = requests.Session()
    r = session.get(LOGIN_URL)
    soup = BeautifulSoup(r.text, "html.parser")

    csrf = soup.find("input", {"name": "__vtrftk"})
    if not csrf:
        raise RuntimeError("CSRF token not found")

    payload = {
        "__vtrftk": csrf["value"],
        "username": USERNAME,
        "password": PASSWORD,
        "module": "Users",
        "action": "Login"
    }
    session.post(LOGIN_URL, data=payload)
    return session


def fetch_all_leads() -> List[Dict]:
    page, all_leads = 1, []

    while True:
        payload = {
            "access_token": ACCESS_TOKEN,
            "useruniqueid": USER_ID,
            "module": "Leads",
            "page": page
        }

        r = requests.post(LIST_API_URL, data=payload)
        data = r.json().get("result", {})

        records = data.get("records", [])
        more = data.get("moreRecords", False)

        if not records:
            break

        all_leads.extend(records)
        if not more:
            break

        page += 1
        time.sleep(0.3)

    return all_leads
