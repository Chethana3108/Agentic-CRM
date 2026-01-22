from typing import Dict, List, Optional
from crm_api import fetch_all_leads, crm_login

def get_all_leads() -> List[Dict]:
    return fetch_all_leads()

def get_lead_by_id(lead_id: str) -> Optional[Dict]:
    for lead in fetch_all_leads():
        if lead.get("leadid") == lead_id:
            return lead
    return None

def update_lead_fields(lead_id: str, fields: Dict) -> Dict:
    session = crm_login()
    url = "https://central.crm-doctor.com/crmsites/vaishnavitandelcrm510/modules/Mobile/v1/saveRecord"

    payload = {
        "access_token": "YOUR_ACCESS_TOKEN",
        "useruniqueid": "46",
        "module": "Leads",
        "record": lead_id,
        **fields
    }

    return session.post(url, data=payload).json()
