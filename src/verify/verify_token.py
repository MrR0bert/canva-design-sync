import os
import json
import requests
from dotenv import load_dotenv
from types import SimpleNamespace

load_dotenv()

CLIENT_ID = os.getenv( "CLIENT_ID" )
CLIENT_SECRET = os.getenv( "CLIENT_SECRET" )
TOKEN_FILE = os.getenv( "TOKEN_FILE" )

def load_token_file( filename ):
    with open( filename ) as f:
        return json.load(f, object_hook=lambda d: SimpleNamespace(**d))

def get_token( refresh_token ):
    token_url = "https://api.canva.com/rest/v1/oauth/token"
    data = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token
    }
    # Basic Auth with client ID + secret
    auth_header = requests.auth.HTTPBasicAuth(CLIENT_ID, CLIENT_SECRET)

    response = requests.post(token_url, data=data, auth=auth_header)
    try:
        response.raise_for_status()
    except requests.HTTPError as e:
        print("Token request failed:", e.response.text)
        return
    
    tokens = response.json()
    
    with open(TOKEN_FILE, "w") as f:
        json.dump(tokens, f, indent=4)

    return SimpleNamespace(**tokens)

def get_designs( access_token ):
    """Simple verification: list folders shared with the account"""
    if not access_token:
        print("No access token found in tokens")
        return

    headers = {"Authorization": f"Bearer {access_token}"}
    url = "https://api.canva.com/rest/v1/designs?limit=20"  # small limit for verification
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print("Failed to list designs:", response.status_code, response.text)
        return

    data = response.json()
    print("\n=== Verification: Designs shared with this account ===")
    for design in data.get("items", []):
        print(f"- {design.get('title')} (id: {design.get('id')})")
    print("=== End verification ===\n")

def verify_token():
    print("== Verifying existing tokens ==")

    # Get token info
    tokeninfo = load_token_file( "canva_tokens.json" )

    # Convert refresh token into an actual access_token
    new_token = get_token( tokeninfo.refresh_token )

    print(f"- New Access Token: {new_token.access_token}")

    get_designs(new_token.access_token)

    print("== End of verification ==")

if __name__ == "main":
    verify_token