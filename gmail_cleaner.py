#!/usr/bin/env python3
"""
Gmail Cleaner - Automated Email Deletion Tool
Deletes emails from Promotions, Social, Updates categories and company emails from Primary inbox
"""

import os
import pickle
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import argparse
import time
from typing import List, Dict

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

# Gmail category labels
CATEGORY_LABELS = {
    'promotions': 'CATEGORY_PROMOTIONS',
    'social': 'CATEGORY_SOCIAL',
    'updates': 'CATEGORY_UPDATES'
}

class GmailCleaner:
    def __init__(self, dry_run=True):
        self.dry_run = dry_run
        self.service = None
        self.deleted_count = 0

    def authenticate(self):
        """Authenticate with Gmail API"""
        creds = None

        # Token file stores the user's access and refresh tokens
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                creds = pickle.load(token)

        # If no valid credentials, let user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    print("ERROR: credentials.json not found!")
                    print("Please follow the setup instructions in README.md")
                    return False

                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)

            # Save credentials for next run
            with open('token.pickle', 'wb') as token:
                pickle.dump(creds, token)

        self.service = build('gmail', 'v1', credentials=creds)
        print("✓ Successfully authenticated with Gmail")
        return True

    def get_messages_by_query(self, query: str, max_results: int = None) -> List[str]:
        """Get message IDs matching a query"""
        try:
            message_ids = []
            page_token = None

            while True:
                results = self.service.users().messages().list(
                    userId='me',
                    q=query,
                    pageToken=page_token,
                    maxResults=500
                ).execute()

                messages = results.get('messages', [])
                message_ids.extend([msg['id'] for msg in messages])

                page_token = results.get('nextPageToken')
                if not page_token or (max_results and len(message_ids) >= max_results):
                    break

                time.sleep(0.1)  # Rate limiting

            if max_results:
                message_ids = message_ids[:max_results]

            return message_ids

        except HttpError as error:
            print(f'An error occurred: {error}')
            return []

    def delete_messages(self, message_ids: List[str], batch_size: int = 1000):
        """Delete messages in batches"""
        if not message_ids:
            return

        total = len(message_ids)

        if self.dry_run:
            print(f"[DRY RUN] Would delete {total} messages")
            return

        print(f"Deleting {total} messages...")

        for i in range(0, total, batch_size):
            batch = message_ids[i:i + batch_size]

            try:
                # Use batch delete for efficiency
                self.service.users().messages().batchDelete(
                    userId='me',
                    body={'ids': batch}
                ).execute()

                self.deleted_count += len(batch)
                print(f"  Deleted {self.deleted_count}/{total} messages...")
                time.sleep(0.5)  # Rate limiting

            except HttpError as error:
                print(f'Error deleting batch: {error}')

    def clean_category(self, category_name: str):
        """Delete all emails from a specific category"""
        label = CATEGORY_LABELS.get(category_name.lower())
        if not label:
            print(f"Unknown category: {category_name}")
            return

        print(f"\n📧 Processing {category_name.upper()} category...")

        query = f"category:{category_name.lower()}"
        message_ids = self.get_messages_by_query(query)

        print(f"Found {len(message_ids)} emails in {category_name.upper()}")
        self.delete_messages(message_ids)

    def clean_company_emails(self):
        """Delete company/marketing emails from Primary inbox"""
        print("\n📧 Processing COMPANY emails in Primary inbox...")

        # Query for common patterns in company/marketing emails
        # These patterns help identify automated emails from companies
        queries = [
            # Emails with unsubscribe links (typical marketing emails)
            'category:primary unsubscribe',
            # Newsletter patterns
            'category:primary (newsletter OR "mailing list")',
            # No-reply emails (automated company emails)
            'category:primary from:noreply',
            'category:primary from:no-reply',
            # Common marketing domains
            'category:primary from:@*.marketing',
            'category:primary from:@*.promo',
            # Automated notifications
            'category:primary (from:notification OR from:notifications)',
            'category:primary subject:"do not reply"',
        ]

        all_message_ids = set()

        for query in queries:
            print(f"  Searching: {query}")
            message_ids = self.get_messages_by_query(query)
            all_message_ids.update(message_ids)
            time.sleep(0.2)

        print(f"Found {len(all_message_ids)} company emails in Primary")
        self.delete_messages(list(all_message_ids))

    def clean_all_categories(self):
        """Clean all categories: Promotions, Social, Updates"""
        for category in ['promotions', 'social', 'updates']:
            self.clean_category(category)

    def get_stats(self):
        """Get email statistics"""
        print("\n📊 Gmail Statistics:")

        for category_name, label in CATEGORY_LABELS.items():
            query = f"category:{category_name}"
            count = len(self.get_messages_by_query(query, max_results=1000))
            print(f"  {category_name.capitalize()}: ~{count} emails")

        # Company emails in primary
        query = "category:primary unsubscribe"
        count = len(self.get_messages_by_query(query, max_results=1000))
        print(f"  Company emails (estimated): ~{count} emails")


def main():
    parser = argparse.ArgumentParser(
        description='Automated Gmail cleaner for Promotions, Social, Updates, and company emails'
    )
    parser.add_argument(
        '--mode',
        choices=['stats', 'clean-categories', 'clean-companies', 'clean-all'],
        default='stats',
        help='Operation mode (default: stats)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        default=True,
        help='Dry run mode - show what would be deleted without actually deleting (default: True)'
    )
    parser.add_argument(
        '--execute',
        action='store_true',
        help='Actually delete emails (disables dry-run mode)'
    )
    parser.add_argument(
        '--category',
        choices=['promotions', 'social', 'updates'],
        help='Clean specific category only'
    )

    args = parser.parse_args()

    # Determine dry-run mode
    dry_run = not args.execute

    print("=" * 60)
    print("Gmail Cleaner")
    print("=" * 60)

    if dry_run:
        print("⚠️  DRY RUN MODE - No emails will be deleted")
        print("    Use --execute flag to actually delete emails\n")
    else:
        print("⚠️  EXECUTE MODE - Emails WILL BE DELETED!")
        response = input("Are you sure you want to continue? (yes/no): ")
        if response.lower() != 'yes':
            print("Cancelled.")
            return
        print()

    cleaner = GmailCleaner(dry_run=dry_run)

    if not cleaner.authenticate():
        return

    if args.mode == 'stats':
        cleaner.get_stats()

    elif args.mode == 'clean-categories':
        if args.category:
            cleaner.clean_category(args.category)
        else:
            cleaner.clean_all_categories()

    elif args.mode == 'clean-companies':
        cleaner.clean_company_emails()

    elif args.mode == 'clean-all':
        cleaner.clean_all_categories()
        cleaner.clean_company_emails()

    print("\n" + "=" * 60)
    if not dry_run and cleaner.deleted_count > 0:
        print(f"✓ Successfully deleted {cleaner.deleted_count} emails")
    print("Done!")
    print("=" * 60)


if __name__ == '__main__':
    main()
