import os
import pyperclip
from datetime import datetime
import asyncio
from playwright.async_api import async_playwright
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

PASTEHUB_URL = "https://pastehub.ir/plaintexts"
SCOPES = ['https://www.googleapis.com/auth/gmail.send']
GMAIL_TO = "sajjad.rgz@gmail.com"
CREDENTIALS_FILE = "credentials.json"  # from Google Cloud Console
TOKEN_FILE = "token.json"  # saved auth data

async def save_clipboard_to_pastehub():
    clipboard_text = pyperclip.paste()

    if not clipboard_text.strip():
        print("Clipboard is empty — nothing to upload.")
        return

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  
        page = await browser.new_page()

        
        await page.goto(PASTEHUB_URL)

        
        
        await page.fill('textarea[id="clipboardvalue_1"]', clipboard_text)

        
        await page.fill('input[id="title_1"]', f"Clipboard {datetime.now():%Y-%m-%d}")
        await page.fill('input[name="password"]', f"Codeefactory {datetime.now():%Y-%m-%d}")
        
        await page.select_option('select[name="lifedate"]', "30d")
        await asyncio.sleep(1)
        
        await page.click('button[id="subbtn"]')
        await asyncio.sleep(2)
        
        
        await page.get_by_text("مشاهده کلیپ برد").click()

        await page.wait_for_load_state("networkidle")
        print("✅ Uploaded! Current page:", page.url)

        await browser.close()

def get_gmail_service():
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)

def send_email(service, to, subject, body):
    from email.mime.text import MIMEText
    import base64

    message = MIMEText(body)
    message['to'] = to
    message['subject'] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    message = {'raw': raw}
    service.users().messages().send(userId="me", body=message).execute()
    print(f"📧 Email sent to {to}")

async def main():
    url = await save_clipboard_to_pastehub()
    if url:
        service = get_gmail_service()
        send_email(service, GMAIL_TO, "Daily Clipboard Paste", f"Your paste is here:\n{url}")

if __name__ == "__main__":
    asyncio.run(main())