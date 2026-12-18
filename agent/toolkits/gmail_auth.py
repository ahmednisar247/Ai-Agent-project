import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from agent.toolkits.gmail import CREDS, SCOPES, TOKEN


def get_credentials() -> Credentials:
    creds = None
    if TOKEN.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if creds and creds.valid:
        return creds
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    else:
        raise RuntimeError("Gmail not signed in or login expired. "
                           "Run: python -m agent.toolkits.gmail_auth")
    TOKEN.write_text(creds.to_json())
    return creds


if __name__ == "__main__":
    flow = InstalledAppFlow.from_client_secrets_file(str(CREDS), SCOPES)
    creds = flow.run_local_server(port=0)
    TOKEN.write_text(creds.to_json())
    os.chmod(TOKEN, 0o600)
    print("Signed in. Token saved to", TOKEN)
