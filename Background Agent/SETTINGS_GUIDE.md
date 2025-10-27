# Settings Guide - API Key Configuration

## Overview

The Background Agent now includes a user-friendly Settings page where you can securely configure API keys for Notion, Airtable, and Google Sheets exports. All API keys are encrypted and stored locally.

## Accessing Settings

1. Open the application at `http://localhost:8000`
2. Click the **"⚙️ Settings"** button in the navigation
3. Or directly navigate to `http://localhost:8000/static/settings.html`

## Security Features

### Encryption
- All API keys are encrypted using **Fernet** (symmetric encryption)
- Encryption key is generated automatically and stored in `encryption.key`
- Keys are never stored in plain text
- Keys are never transmitted to external servers

### Local Storage
- All data is stored in your local SQLite database
- No cloud storage or external services involved
- Full control over your sensitive data

## Configuring API Keys

### Notion Integration

1. **Get Your API Token**:
   - Go to [https://www.notion.so/my-integrations](https://www.notion.so/my-integrations)
   - Click "New integration"
   - Give it a name (e.g., "Background Agent")
   - Copy the "Internal Integration Token" (starts with `secret_`)

2. **Configure in Background Agent**:
   - Paste the token in the "Notion API Token" field
   - Click "Save Settings"

3. **Share Your Database**:
   - Open the Notion database you want to export to
   - Click "Share" in the top right
   - Invite your integration
   - Copy the database ID from the URL

4. **When Exporting**:
   - Select "Export Notion"
   - Enter your database ID
   - Click "Export to Notion"

### Airtable Integration

1. **Get Your API Key**:
   - Go to [https://airtable.com/create/tokens](https://airtable.com/create/tokens)
   - Click "Create new token"
   - Give it a name (e.g., "Background Agent")
   - Add scopes: `data.records:read` and `data.records:write`
   - Add access to your base
   - Click "Create token"
   - Copy the token (starts with `pat`)

2. **Configure in Background Agent**:
   - Paste the token in the "Airtable API Key" field
   - Click "Save Settings"

3. **Get Your Base ID**:
   - Open your Airtable base
   - Look at the URL: `https://airtable.com/[BASE_ID]/...`
   - The BASE_ID starts with `app`

4. **When Exporting**:
   - Select "Export Airtable"
   - Enter your Base ID
   - Enter table name (default: "Products")
   - Click "Export to Airtable"

### Google Sheets Integration

1. **Create Service Account**:
   - Go to [Google Cloud Console](https://console.cloud.google.com)
   - Create or select a project
   - Enable "Google Sheets API" and "Google Drive API"
   - Go to "IAM & Admin" → "Service Accounts"
   - Click "Create Service Account"
   - Give it a name and description
   - Click "Create and Continue"
   - Skip optional steps
   - Click "Done"

2. **Create Key**:
   - Click on your service account
   - Go to "Keys" tab
   - Click "Add Key" → "Create new key"
   - Choose "JSON"
   - Download the JSON file

3. **Configure in Background Agent**:
   - Open the downloaded JSON file in a text editor
   - Copy the **entire JSON content**
   - Paste it in the "Google Service Account Credentials" field
   - Click "Save Settings"

4. **Share Your Spreadsheet**:
   - Open (or create) a Google Spreadsheet
   - Click "Share"
   - Enter the service account email (found in the JSON: `client_email`)
   - Give it "Editor" access
   - Click "Share"

5. **When Exporting**:
   - Select "Export Sheets"
   - (Optional) Enter spreadsheet ID to update existing sheet
   - Leave empty to create a new spreadsheet
   - Click "Export to Google Sheets"

## Features

### Status Indicators
- **Configured ✓** (Green): API key is set
- **Not Configured** (Gray): API key is missing

### Test Connections
Click "🔍 Test Connections" to validate:
- Token/key format is correct
- JSON structure is valid (for Google)
- Service account email (for Google)

Note: This only validates format, not actual connectivity.

### Show/Hide Passwords
- Click "👁️ Show" to reveal API keys
- Click "🙈 Hide" to hide them again

### Clear All Settings
- Click "🗑️ Clear All" to remove all API keys
- You'll be asked to confirm
- This action cannot be undone

## Troubleshooting

### Notion Export Fails
- ✅ Verify token starts with `secret_`
- ✅ Make sure you shared the database with your integration
- ✅ Check that database ID is correct
- ✅ Ensure integration has write permissions

### Airtable Export Fails
- ✅ Verify token starts with `pat`
- ✅ Check that base ID is correct (starts with `app`)
- ✅ Ensure token has `data.records:write` scope
- ✅ Verify token has access to your base

### Google Sheets Export Fails
- ✅ Verify JSON is valid (no syntax errors)
- ✅ Ensure you pasted the **complete** JSON
- ✅ Check that Google Sheets API is enabled
- ✅ Verify you shared the spreadsheet with the service account email
- ✅ Give service account "Editor" (not "Viewer") access

### "Not Configured" Error
- Make sure you saved your settings
- Re-enter the API key and click "Save Settings"
- Check for any error notifications

### Encryption Key Issues
If you delete `encryption.key`:
- A new key will be generated
- Previously saved API keys will be unreadable
- You'll need to re-enter all API keys

## Privacy & Security

### What We Store
- Encrypted API tokens
- No user credentials
- No exported data (only metadata)

### What We Don't Store
- Your actual product data (only in exports)
- Your passwords
- Any personal information

### Best Practices
1. **Keep encryption.key secure**: Back it up but don't share it
2. **Use least privilege**: Only grant necessary permissions
3. **Rotate keys**: Periodically regenerate API keys
4. **Monitor usage**: Check your API usage in respective platforms
5. **Revoke when done**: If you stop using the app, revoke tokens

## API Permissions Summary

### Notion
- **Read**: Access to shared databases
- **Write**: Create new pages/records

### Airtable
- **Read**: Read records from bases
- **Write**: Create/update records

### Google Sheets
- **Full access**: Service accounts need full spreadsheet access
- **Scoped to shared**: Only accesses spreadsheets you explicitly share

## Migration from .env

If you previously used `.env` for API keys:

1. The new Settings page takes precedence
2. You can leave `.env` as-is (for backwards compatibility)
3. Configure in Settings UI for better security
4. Keys in Settings are encrypted, keys in `.env` are plain text

## Support

For issues:
1. Check the Settings page help section
2. Review this guide
3. Test your API keys directly on their respective platforms
4. Check application logs for detailed error messages

## Updates

The settings system is designed to be flexible:
- New integration options can be added easily
- Settings are versioned for future updates
- Migration paths are planned for major changes

