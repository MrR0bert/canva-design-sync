import os
import webbrowser
import requests
import json

from urllib.parse import urlencode
from flask import Flask, request
from threading import Thread
from dotenv import load_dotenv

from src.bootstrap.pkce import generate_code_challenge,generate_code_verifier

load_dotenv()

# =====================
# CONFIGURATION
# =====================
CLIENT_ID = os.getenv( "CLIENT_ID" )
CLIENT_SECRET = os.getenv( "CLIENT_SECRET" )
REDIRECT_URI = os.getenv( "REDIRECT_URI" )
SCOPES = ["asset:read", "folder:read", "design:content:read", "design:meta:read"]
TOKEN_FILE = os.getenv( "TOKEN_FILE" )

# =====================
# Flask server
# =====================
app = Flask(__name__)
auth_code_container = {"code": None}

@app.route("/callback")
def callback():
    error = request.args.get("error")
    if error:
        return f"Error: {error}", 400
    auth_code_container["code"] = request.args.get("code")

    func = request.environ.get("werkzeug.server.shutdown")
    if func is not None:
        func()
        
    return "Authorization successful! You can close this window."

def verify_tokens(tokens):
    """Simple verification: list folders shared with the account"""
    access_token = tokens.get("access_token")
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


# =====================
# Bootstrap function
# =====================
def run_bootstrap():
    # Generate PKCE values
    code_verifier = generate_code_verifier()
    code_challenge = generate_code_challenge(code_verifier)

    # Construct OAuth URL
    params = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "scope": " ".join(SCOPES),
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
    }
    auth_url = f"https://www.canva.com/api/oauth/authorize?{urlencode(params)}"

    print("Opening browser for Canva authorization...")
    webbrowser.open(auth_url)

    # Start Flask server in background thread
    server_thread = Thread(target=lambda: app.run(host="127.0.0.1", port=8000, debug=False, use_reloader=False))
    server_thread.daemon = True
    server_thread.start()

    # Wait for authorization code
    print("Waiting for authorization...")
    while auth_code_container["code"] is None:
        pass

    auth_code = auth_code_container["code"]
    print(f"Authorization code received: {auth_code}")

    # Exchange code for tokens (official Canva token endpoint)
    token_url = "https://api.canva.com/rest/v1/oauth/token"
    data = {
        "grant_type": "authorization_code",
        "code": auth_code,
        "redirect_uri": REDIRECT_URI,
        "code_verifier": code_verifier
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

    # Save tokens
    with open(TOKEN_FILE, "w") as f:
        json.dump(tokens, f, indent=4)

    print(f"Tokens saved to {TOKEN_FILE}")
    print("Bootstrap complete!")

    # Verify the tokens by listing folders
    verify_tokens(tokens)

if __name__ == "__main__":
    run_bootstrap()
