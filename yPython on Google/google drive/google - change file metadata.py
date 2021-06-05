"""
y, 2021.2.10 - 11
google - change file metadata.py
https://developers.google.com/drive/api/v3/reference/files
"""

import pickle
from googleapiclient.discovery import build
from apiclient import errors
import textwrap

###########################################
print(' create service '.center(32, '-'))

with open('token.pickle', 'rb') as token:
    credentials = pickle.load(token)
print(textwrap.fill(f"credentials={vars(credentials)}", width=128))

service = build('drive', 'v3', credentials=credentials)

##############################################
print(' rename a file '.center(32, '-'))


def rename_file(service, file_id, new_title):
    try:
        response = service.files().update(fileId=file_id, body={'name': new_title}).execute()
        print(textwrap.fill(f"response={response}", width=100))
        """
        {'kind': 'drive#file', 'id': '1o7CY504d-0SlrUbihnxFoDdwL6iwnq7qGEu_fInKOBs', 'name': 'renamed', 
        'mimeType': 'application/vnd.google-apps.spreadsheet'}
        """
    except errors.HttpError as error:
        print('An error occurred: %s' % error)
        return None


def change_mimetype(service, file_id, new_mime_type):
    """
    y,  2021.2.11

    Note
    ----
    . https://stackoverflow.com/questions/48916708/how-to-change-mimetype-of-a-file-in-google-drive-using-the-rest-api
        .. looks like the mimeType property is not working.
    """
    raise NotImplementedError('not able to change mimeType ... 2021.2.11')
    try:
        response = service.files().update(fileId=file_id, body={'mimeType': new_mime_type}).execute()
        print(textwrap.fill(f"response={response}", width=100))
        """
        response={'kind': 'drive#file', 'id': '1o7CY504d-0SlrUbihnxFoDdwL6iwnq7qGEu_fInKOBs', 'name':
        'application/vnd.google-apps.spreadsheet', 'mimeType': 'application/vnd.google-apps.spreadsheet'}
        """
    except errors.HttpError as error:
        print('An error occurred: %s' % error)
        return None


file_id = '1o7CY504d-0SlrUbihnxFoDdwL6iwnq7qGEu_fInKOBs'

# rename_file(service, file_id, 'renamed')

# file_id = "1VM_o-EDrUuRs6A2OIHPDZg8QXAkvK_YF"

mime_type_of_google_sheets = 'application/vnd.google-apps.spreadsheet'
mime_type_of_xls = 'application/vnd.ms-excel'
mime_type_of_xlsx = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
mime_type_of_csv = 'text/csv'
change_mimetype(service, file_id, mime_type_of_xls)
