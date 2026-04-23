from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
import datetime
import os
import pickle

SCOPES = ['https://www.googleapis.com/auth/calendar']


def create_calendar_event(patient_name, doctor, date, time):

    creds = None

    # Load saved token
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)

    # If no valid token → login once
    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)

            creds = flow.run_local_server(port=0)

        # Save token for future runs
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)

    service = build('calendar', 'v3', credentials=creds)

    start_time = datetime.datetime.strptime(
    date + " " + time, "%Y-%m-%d %I:%M %p"
)

    end_time = start_time + datetime.timedelta(hours=1)

    event = {
        'summary': f'MedSched Appointment - {patient_name}',
        'description': f'Doctor: {doctor}',
        'start': {
            'dateTime': start_time.isoformat(),
            'timeZone': 'Asia/Kolkata',
        },
        'end': {
            'dateTime': end_time.isoformat(),
            'timeZone': 'Asia/Kolkata',
        },
    }

    service.events().insert(calendarId='primary', body=event).execute()