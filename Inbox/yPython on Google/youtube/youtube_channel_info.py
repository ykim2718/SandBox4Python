"""
y, 2025.10.31
youtube_channel_info.py
Google Cloud REST API: YouTube Data API v3
"""

import os
import google_auth_oauthlib.flow
import googleapiclient.discovery
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

# --- API and Scope Definitions ---
API_SERVICE_NAME = "youtube"
API_VERSION = "v3"
SCOPES = ["https://www.googleapis.com/auth/youtube.readonly"]

# --- File Definitions ---
CLIENT_SECRETS_FILE = '<GOOGLE_OAUTH_CLIENT_FILE>.json'
TOKEN_FILE = f"token_{API_SERVICE_NAME}_{API_VERSION}.json"


def get_authenticated_service():
    """
    Runs the one-time browser flow to get and save a token.
    If a token already exists, it will refresh it.
    """
    creds = None

    # Check if the token file already exists
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    # If there are no (valid) credentials, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print(f"Refreshing expired token for {API_SERVICE_NAME}...")
            creds.refresh(Request())
        else:
            # This is the part that will trigger the browser pop-up
            print(f"No valid token found. Running one-time setup...")
            print("A browser window will open for you to authorize this script.")

            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRETS_FILE, SCOPES)

            # This line opens the browser
            creds = flow.run_local_server(port=0)

        # Save the new credentials (with the refresh token)
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
            print(f"Credentials successfully saved to {TOKEN_FILE}.")

    # Build and return the service
    print(f"Successfully authenticated for {API_SERVICE_NAME}.")
    return googleapiclient.discovery.build(
        API_SERVICE_NAME, API_VERSION, credentials=creds)


def list_my_owned_channels(service):
    """Lists the channel(s) owned by the authenticated user."""
    try:
        request = service.channels().list(
            part="snippet",  # 'snippet' contains the title
            mine=True  # This is the key parameter
        )
        response = request.execute()

        channels = response.get("items", [])
        if not channels:
            print("No channels found for the authenticated user.")
            return

        print("\n--- Channels You Own ---")
        for channel in channels:
            title = channel["snippet"]["title"]
            channel_id = channel["id"]
            print(f"  Name: {title} (ID: {channel_id})")

    except Exception as e:
        print(f"An error occurred: {e}")


def get_channel_name_no_browser():
    """
    Authenticates using a saved token file and prints the
    channel name for the authenticated user.
    """
    creds = None

    # Check if the token file exists
    if not os.path.exists(TOKEN_FILE):
        print(f"Error: Token file '{TOKEN_FILE}' not found.")
        print("You must run this script once on a machine with a browser")
        print("to generate the token file.")
        return

    # Load credentials from the token file
    try:
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    except Exception as e:
        print(f"Error loading credentials from {TOKEN_FILE}: {e}")
        return

    # If credentials have expired, refresh them
    if creds.expired and creds.refresh_token:
        print("Refreshing expired token...")
        try:
            creds.refresh(Request())
            # Save the new, refreshed credentials
            with open(TOKEN_FILE, 'w') as token:
                token.write(creds.to_json())
            print("Token refreshed and saved.")
        except Exception as e:
            print(f"Error refreshing token: {e}")
            print("You may need to re-authorize by deleting the token file and running locally.")
            return

    # Build the Data API service
    try:
        print("Building YouTube Data API service...")
        data_service = googleapiclient.discovery.build(
            API_SERVICE_NAME, API_VERSION, credentials=creds)

        # --- Call the API to get the channel name ---
        request = data_service.channels().list(
            part="snippet",  # 'snippet' contains the title
            mine=True  # 'mine=True' gets the authenticated user's channel
        )
        response = request.execute()

        if not response.get("items"):
            print("Could not find a channel for the authenticated user.")
        else:
            channel_title = response["items"][0]["snippet"]["title"]
            channel_id = response["items"][0]["id"]
            print("\n--- Successfully found channel ---")
            print(f"Channel Name: {channel_title}")
            print(f"Channel ID:   {channel_id}")

    except Exception as e:
        print(f"An error occurred while building or calling the API: {e}")


if __name__ == "__main__":
    if not os.path.exists(CLIENT_SECRETS_FILE):
        print(f"Error: {CLIENT_SECRETS_FILE} not found.")
    else:
        if not os.path.exists(TOKEN_FILE):
            print(f"Warning: {TOKEN_FILE} not found.")
        os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"
        service = get_authenticated_service()
        list_my_owned_channels(service)
        get_channel_name_no_browser()
