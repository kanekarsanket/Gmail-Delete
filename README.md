# Gmail Cleaner - Automated Email Deletion Tool

Automatically delete emails from Gmail's Promotions, Social, and Updates categories, plus company/marketing emails from your Primary inbox.

## Features

- ✅ Delete all emails from **Promotions** category
- ✅ Delete all emails from **Social** category
- ✅ Delete all emails from **Updates** category
- ✅ Smart detection and deletion of **company/marketing emails** from Primary inbox
- ✅ **Dry-run mode** by default (safe testing)
- ✅ Batch processing for efficiency
- ✅ Statistics view to see what you have

## Prerequisites

- Python 3.7 or higher
- A Google account with Gmail
- Google Cloud Project with Gmail API enabled

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Google Cloud Project & Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing one)
3. Enable the Gmail API:
   - Go to "APIs & Services" > "Library"
   - Search for "Gmail API"
   - Click "Enable"

4. Create OAuth 2.0 Credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Desktop app" as application type
   - Name it (e.g., "Gmail Cleaner")
   - Click "Create"

5. Download credentials:
   - Click the download icon next to your OAuth 2.0 Client ID
   - Save the file as `credentials.json` in this project directory

### 3. First-Time Authentication

When you run the script for the first time, it will:
1. Open a browser window
2. Ask you to log in to your Google account
3. Request permission to access your Gmail
4. Save a `token.pickle` file for future use

## Usage

### View Statistics (Default - Safe)

See how many emails are in each category without deleting anything:

```bash
python gmail_cleaner.py --mode stats
```

### Dry Run (Test Mode)

See what would be deleted without actually deleting:

```bash
# Test cleaning all categories
python gmail_cleaner.py --mode clean-all --dry-run

# Test cleaning specific category
python gmail_cleaner.py --mode clean-categories --category promotions --dry-run

# Test cleaning company emails
python gmail_cleaner.py --mode clean-companies --dry-run
```

### Actually Delete Emails

⚠️ **WARNING**: This will permanently delete emails!

```bash
# Clean all categories and company emails
python gmail_cleaner.py --mode clean-all --execute

# Clean only Promotions, Social, and Updates
python gmail_cleaner.py --mode clean-categories --execute

# Clean only a specific category
python gmail_cleaner.py --mode clean-categories --category promotions --execute

# Clean only company emails from Primary inbox
python gmail_cleaner.py --mode clean-companies --execute
```

## How It Works

### Category Deletion
Gmail automatically categorizes emails into:
- **Promotions**: Marketing emails, deals, offers
- **Social**: Social network notifications
- **Updates**: Confirmations, receipts, statements

The tool queries Gmail API for emails in these categories and deletes them.

### Company Email Detection
For the Primary inbox, the tool identifies company/marketing emails using patterns like:
- Emails with "unsubscribe" links
- No-reply addresses (`noreply@`, `no-reply@`)
- Newsletter patterns
- Marketing domains (`@*.marketing`, `@*.promo`)
- Automated notifications
- "Do not reply" in subject

## Safety Features

1. **Dry-run by default**: Won't delete anything unless you use `--execute`
2. **Confirmation prompt**: Asks "Are you sure?" before deleting
3. **Batch processing**: Handles large volumes efficiently
4. **Rate limiting**: Prevents API quota issues

## Command Line Options

```
--mode              Operation mode:
                    - stats: Show statistics (default)
                    - clean-categories: Clean Promotions/Social/Updates
                    - clean-companies: Clean company emails from Primary
                    - clean-all: Clean everything

--category          Specific category to clean (promotions, social, updates)

--dry-run           Test mode - show what would be deleted (default: True)

--execute           Actually delete emails (disables dry-run)
```

## Examples

```bash
# Step 1: Check what you have
python gmail_cleaner.py --mode stats

# Step 2: Test deletion (dry-run)
python gmail_cleaner.py --mode clean-all --dry-run

# Step 3: Actually delete (if you're sure!)
python gmail_cleaner.py --mode clean-all --execute
```

## Files

- `gmail_cleaner.py` - Main script
- `credentials.json` - OAuth credentials (you download this)
- `token.pickle` - Saved authentication token (auto-generated)
- `requirements.txt` - Python dependencies

## Security Notes

- `credentials.json` and `token.pickle` contain sensitive data
- These files are in `.gitignore` and should NEVER be committed to git
- Keep these files secure and private
- The app only requests `gmail.modify` scope (read and delete, not send)

## Troubleshooting

**"credentials.json not found"**
- Follow setup step 2 to download credentials from Google Cloud Console

**"Access blocked: This app's request is invalid"**
- Make sure you enabled Gmail API in Google Cloud Console
- Verify OAuth consent screen is configured

**"Rate limit exceeded"**
- The script includes rate limiting, but if you hit limits, wait a few minutes

**Want to revoke access?**
- Go to [Google Account Permissions](https://myaccount.google.com/permissions)
- Remove "Gmail Cleaner" app

## License

MIT License - Use at your own risk. Always test with dry-run first!

## Disclaimer

This tool permanently deletes emails. Always use dry-run mode first to verify what will be deleted. The author is not responsible for accidentally deleted emails.
