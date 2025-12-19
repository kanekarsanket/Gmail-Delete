# Quick Start Guide

Get started with Gmail Cleaner in 5 minutes!

## Step 1: Install Dependencies (1 minute)

```bash
pip install -r requirements.txt
```

## Step 2: Get Gmail API Credentials (3 minutes)

### Option A: Detailed Steps

1. Visit: https://console.cloud.google.com/
2. Create a new project or select existing
3. Click "Enable APIs and Services"
4. Search "Gmail API" and enable it
5. Go to "Credentials" tab
6. Click "Create Credentials" → "OAuth client ID"
7. Select "Desktop app"
8. Download the JSON file
9. Save it as `credentials.json` in this folder

### Option B: Quick Link

1. Go to: https://console.cloud.google.com/apis/credentials
2. Create OAuth client ID (Desktop app)
3. Download as `credentials.json`

## Step 3: Test Run (1 minute)

```bash
# See your email stats
python gmail_cleaner.py --mode stats

# Test what would be deleted (safe - doesn't actually delete)
python gmail_cleaner.py --mode clean-all --dry-run
```

## Step 4: Actually Clean (when ready)

```bash
# Delete emails from Promotions, Social, Updates + company emails
python gmail_cleaner.py --mode clean-all --execute
```

## Common Use Cases

### Just check what I have
```bash
python gmail_cleaner.py --mode stats
```

### Only clean Promotions
```bash
python gmail_cleaner.py --mode clean-categories --category promotions --execute
```

### Only clean company emails from Primary
```bash
python gmail_cleaner.py --mode clean-companies --execute
```

### Clean everything
```bash
python gmail_cleaner.py --mode clean-all --execute
```

## Tips

- ✅ Always test with `--dry-run` first
- ✅ Start with `--mode stats` to see what you have
- ✅ Try one category first before cleaning all
- ✅ The script is safe by default (dry-run mode)

## Need Help?

- Check the full [README.md](README.md) for detailed info
- Make sure `credentials.json` is in this folder
- First run will open a browser for login (this is normal!)
