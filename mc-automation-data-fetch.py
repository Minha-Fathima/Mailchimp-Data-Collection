import os
import requests
import json
from dotenv import load_dotenv
from requests.auth import HTTPBasicAuth

# -------------------- LOAD ENVIRONMENT VARIABLES --------------------

load_dotenv()
#API CALL
API_KEY = os.getenv("MAILCHIMP_API_KEY")
DATA_CENTER = API_KEY.split("-")[-1]
BASE_URL = f"https://{DATA_CENTER}.api.mailchimp.com/3.0"
auth = HTTPBasicAuth("anystring", API_KEY)

# -------------------- HELPER FUNCTION --------------------
def mailchimp_get(endpoint):
    url = f"{BASE_URL}{endpoint}"
    resp = requests.get(url, auth=auth)
    if resp.status_code == 200:
        return resp.json()
    else:
        print(f" Error {resp.status_code}: {resp.text}")
        return None

# -------------------- FETCH CAMPAIGNS --------------------

campaigns = mailchimp_get("/campaigns")

for c in campaigns["campaigns"]:
    if c["type"] == "automation-email":
        print(json.dumps(c, indent=2))

automations = mailchimp_get("/automations")

print(json.dumps(automations, indent=2))


# -------------------- FETCH AUTOMATIONS --------------------

automations = mailchimp_get("/customer-journeys")

if automations and "automations" in automations:
    print(f" Found {len(automations['automations'])} automation flows.\n")

    for flow in automations["automations"]:
        flow_id = flow["id"]
        flow_name = flow["settings"]["title"]
        emails_sent = flow.get("emails_sent", 0)
        status = flow.get("status", "unknown")

        print(f" Flow: {flow_name}")
        print(f"   ID: {flow_id}")
        print(f"   Status: {status}")
        print(f"   Emails Sent (overall): {emails_sent}")

        # STEP 2: Get all emails (campaigns) inside each automation flow
        emails_data = mailchimp_get(f"/automations/{flow_id}/emails")

        if emails_data and "emails" in emails_data:
            for email in emails_data["emails"]:
                email_id = email["id"]
                email_name = email["settings"]["subject_line"]
                print(f"\n    Email: {email_name}")
                print(f"      Email ID: {email_id}")

                # STEP 3: Get detailed report for this email
                report_data = mailchimp_get(f"/reports/{email_id}")

                if report_data:
                    sends = report_data.get("emails_sent", 0)
                    bounces = report_data.get("bounces", {}).get("hard_bounces", 0) + report_data.get("bounces", {}).get("soft_bounces", 0)
                    opens = report_data.get("opens", {}).get("opens_total", 0)
                    clicks = report_data.get("clicks", {}).get("clicks_total", 0)

                    # Compute rates safely
                    delivery_rate = round(((sends - bounces) / sends) * 100, 2) if sends else 0
                    bounce_rate = round((bounces / sends) * 100, 2) if sends else 0
                    open_rate = round(report_data.get("opens", {}).get("open_rate", 0) * 100, 2)
                    click_rate = round(report_data.get("clicks", {}).get("click_rate", 0) * 100, 2)

                    print(f"      ➤ Emails Sent: {sends}")
                    print(f"      ➤ Bounces: {bounces}")
                    print(f"      ➤ Opens: {opens} ({open_rate}%)")
                    print(f"      ➤ Clicks: {clicks} ({click_rate}%)")
                    print(f"      ➤ Delivery Rate: {delivery_rate}%")
                    print(f"      ➤ Bounce Rate: {bounce_rate}%")
        print("\n" + "-" * 80)
else:
    print("No automations found.")

# -------------------- FETCH CUSTOMER JOURNEYS & REPORTS --------------------

journeys = mailchimp_get("/customer-journeys")

if journeys and "journeys" in journeys:
    print(f" Found {len(journeys['journeys'])} customer journeys.\n")
    for j in journeys["journeys"]:
        print(f" Journey: {j['name']}")
        print(f"   ID: {j['id']}")
        print(f"   Status: {j['status']}")
else:
    print(" No customer journeys found.")


# -------------------- FETCH CAMPAIGN REPORTS --------------------

reports = mailchimp_get("/reports")

if reports and "reports" in reports:
    print(f" Found {len(reports['reports'])} reports.\n")
    for r in reports["reports"]:
        print(f" Campaign: {r['campaign_title']}")
        print(f"   Emails Sent: {r['emails_sent']}")
        print(f"   Opens: {r['opens']['opens_total']} ({r['opens']['open_rate']*100:.2f}%)")
        print(f"   Clicks: {r['clicks']['clicks_total']} ({r['clicks']['click_rate']*100:.2f}%)")
        print(f"   Bounces: {r['bounces']['hard_bounces'] + r['bounces']['soft_bounces']}")
else:
    print(" No reports found.")

campaigns = mailchimp_get("/campaigns")
print(f"Found {len(campaigns.get('campaigns', []))} campaigns")
for c in campaigns.get("campaigns", []):
    print(f"{c['id']}  {c['settings']['title']}  | type={c['type']} | status={c['status']}")



