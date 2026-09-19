import base64
import io
import json
from datetime import datetime

from decouple import config
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload




VOLUNTEER_HEADERS = [
    "Full Name",
    "Email Address",
    "Phone Number",
    "Institution",
    "Department / Class",
    "Occupation",
    "T-Shirt Size",
    "Previous Experience",
    "Emergency Contact Name",
    "Emergency Contact Number",
    "Payment Method",
    "Registration Fee",
    "Payment Status",
    "Transaction ID",
    "Volunteer Status",
    "Submitted At",
]
DONATION_HEADERS = [
    "Donor Name",
    "Email Address",
    "Phone Number",
    "Donation Amount",
    "Payment Method",
    "Transaction ID",
    "Anonymous",
    "Submitted At",
]

# ==========================
# Google Configuration
# ==========================

SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/spreadsheets",
]

PARENT_FOLDER_ID = config("GOOGLE_DRIVE_PARENT_FOLDER_ID")

encoded_creds = config("ENCODED_GOOGLE_CREDENTIALS")
decoded_creds = base64.b64decode(encoded_creds)

SERVICE_ACCOUNT_INFO = json.loads(decoded_creds)

credentials = service_account.Credentials.from_service_account_info(
    SERVICE_ACCOUNT_INFO,
    scopes=SCOPES,
)

drive_service = build("drive", "v3", credentials=credentials)
sheets_service = build("sheets", "v4", credentials=credentials)


# ==========================
# Google Drive
# ==========================

def upload_file(file):
    metadata = {
        "name": file.name,
        "parents": [PARENT_FOLDER_ID],
    }

    media = MediaIoBaseUpload(
        file,
        mimetype=file.content_type,
        resumable=True,
    )

    uploaded = drive_service.files().create(
        body=metadata,
        media_body=media,
        fields="id",
    ).execute()

    drive_service.permissions().create(
        fileId=uploaded["id"],
        body={
            "type": "anyone",
            "role": "reader",
        },
    ).execute()

    return uploaded["id"]


def upload_multiple_files(files):
    uploaded_files = []

    for file in files:
        file.open()

        current_date = datetime.now().strftime("%Y%m%d%H%M%S")

        metadata = {
            "name": f"{current_date}_{file.name}",
            "parents": [PARENT_FOLDER_ID],
        }

        stream = io.BytesIO(file.read())

        media = MediaIoBaseUpload(
            stream,
            mimetype=file.content_type,
            resumable=True,
        )

        uploaded = drive_service.files().create(
            body=metadata,
            media_body=media,
            fields="id",
        ).execute()

        drive_service.permissions().create(
            fileId=uploaded["id"],
            body={
                "type": "anyone",
                "role": "reader",
            },
        ).execute()

        uploaded_files.append(uploaded["id"])

    return uploaded_files


def delete_file(file_id):
    drive_service.files().delete(fileId=file_id).execute()


def file_exists(file_id):
    try:
        drive_service.files().get(fileId=file_id).execute()
        return True
    except Exception:
        return False


# ==========================
# Google Sheets
# ==========================

def create_sheet(title, headers=None):
    spreadsheet = {
        "properties": {
            "title": title,
        }
    }

    sheet = sheets_service.spreadsheets().create(
        body=spreadsheet,
        fields="spreadsheetId",
    ).execute()

    spreadsheet_id = sheet["spreadsheetId"]

    drive_service.files().update(
        fileId=spreadsheet_id,
        addParents=PARENT_FOLDER_ID,
        removeParents="root",
        fields="id, parents",
    ).execute()

    if headers:
        sheets_service.spreadsheets().values().update(
            spreadsheetId=spreadsheet_id,
            range="Sheet1!A1",
            valueInputOption="RAW",
            body={
                "values": [headers]
            },
        ).execute()

    return spreadsheet_id
def append_row(spreadsheet_id, row):
    body = {
        "values": [row]
    }

    sheets_service.spreadsheets().values().append(
        spreadsheetId=spreadsheet_id,
        range="Sheet1!A1",
        valueInputOption="USER_ENTERED",
        insertDataOption="INSERT_ROWS",
        body=body,
    ).execute()


def read_rows(spreadsheet_id):
    result = sheets_service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range="Sheet1",
    ).execute()

    return result.get("values", [])


def clear_sheet(spreadsheet_id):
    sheets_service.spreadsheets().values().clear(
        spreadsheetId=spreadsheet_id,
        range="Sheet1",
        body={},
    ).execute()


def delete_sheet(spreadsheet_id):
    drive_service.files().delete(fileId=spreadsheet_id).execute()



def create_event_sheets(event_title):
    volunteer_sheet = create_sheet(
        f"{event_title} - Volunteers",
        headers=VOLUNTEER_HEADERS,
    )

    donation_sheet = create_sheet(
        f"{event_title} - Donations",
        headers=DONATION_HEADERS,
    )

    return {
        "volunteer_sheet_id": volunteer_sheet,
        "donation_sheet_id": donation_sheet,
    }