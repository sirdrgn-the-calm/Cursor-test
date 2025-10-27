# OAuth Setup Guide

## Overview

Background Agent now supports **OAuth authentication** as the primary method for connecting to Notion, Google Sheets, and Airtable. This provides a simpler, more secure way for users to grant access without manually managing API keys.

## Benefits of OAuth

### For End Users:
- ✅ **One-Click Connection** - No need to copy/paste API keys
- ✅ **Secure** - Granular permissions, no long-lived keys
- ✅ **Revokable** - Easy to disconnect from account settings
- ✅ **Better UX** - Seamless integration experience

### For Administrators:
- 🔒 **Secure** - Tokens encrypted in database
- 🔄 **Refresh Tokens** - Automatic token renewal (Google)
- 📊 **Per-User** - Ready for multi-tenant deployments
- 🎯 **Fallback** - Manual API keys still supported

## Setup Instructions

### Prerequisites

1. A publicly accessible URL (for OAuth callbacks)
   - **Development**: Use `ngrok` or similar tunneling service
   - **Production**: Your actual domain (e.g., `https://scraper.yourdomain.com`)

2. Admin access to create OAuth apps on each platform

---

## Notion OAuth Setup

### 1. Create Notion Integration

1. Go to [https://www.notion.so/my-integrations](https://www.notion.so/my-integrations)
2. Click **"+ New integration"**
3. Fill in the details:
   - **Name**: Background Agent
   - **Associated workspace**: Select your workspace
   - **Type**: Public integration

### 2. Configure OAuth

1. In the integration settings, go to **"Distribution"**
2. Enable **"Public Integration"**
3. Add **Redirect URI**:
   ```
   http://localhost:8000/api/oauth/notion/callback
   ```
   (Replace with your actual URL in production)

4. Under **"Capabilities"**, ensure these are selected:
   - Read content
   - Insert content
   - Update content

### 3. Get Credentials

1. Copy the **OAuth client ID**
2. Copy the **OAuth client secret**
3. Add to your `.env` file:
   ```env
   NOTION_CLIENT_ID=your_client_id_here
   NOTION_CLIENT_SECRET=your_client_secret_here
   ```

### 4. Test the Connection

1. Restart your application
2. Go to Settings
3. Click **"🔗 Connect Notion Account"**
4. Authorize the integration
5. Select databases to share

---

## Google OAuth Setup

### 1. Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project or select existing
3. Name it "Background Agent" or similar

### 2. Enable APIs

1. Go to **"APIs & Services" → "Library"**
2. Search and enable:
   - **Google Sheets API**
   - **Google Drive API**

### 3. Create OAuth Credentials

1. Go to **"APIs & Services" → "Credentials"**
2. Click **"Create Credentials" → "OAuth client ID"**
3. If prompted, configure OAuth consent screen:
   - **User Type**: External (for public) or Internal (for organization only)
   - **App name**: Background Agent
   - **User support email**: Your email
   - **Developer contact**: Your email

4. Create OAuth Client ID:
   - **Application type**: Web application
   - **Name**: Background Agent
   - **Authorized redirect URIs**:
     ```
     http://localhost:8000/api/oauth/google/callback
     ```
     (Add your production URL as well if deploying)

### 4. Get Credentials

1. Copy the **Client ID**
2. Copy the **Client Secret**
3. Add to your `.env` file:
   ```env
   GOOGLE_CLIENT_ID=your_client_id_here.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your_client_secret_here
   ```

### 5. Test the Connection

1. Restart your application
2. Go to Settings
3. Click **"🔗 Connect Google Account"**
4. Sign in with Google
5. Grant permissions

---

## Airtable OAuth Setup

### 1. Create OAuth Integration

1. Go to [https://airtable.com/create/oauth](https://airtable.com/create/oauth)
2. Click **"Register new OAuth integration"**
3. Fill in the details:
   - **Integration name**: Background Agent
   - **Integration logo**: (optional)

### 2. Configure OAuth

1. Add **Redirect URL**:
   ```
   http://localhost:8000/api/oauth/airtable/callback
   ```
   (Replace with your actual URL in production)

2. Set **Scopes**:
   - `data.records:read`
   - `data.records:write`
   - `schema.bases:read`

### 3. Get Credentials

1. Copy the **Client ID**
2. Copy the **Client Secret**
3. Add to your `.env` file:
   ```env
   AIRTABLE_CLIENT_ID=your_client_id_here
   AIRTABLE_CLIENT_SECRET=your_client_secret_here
   ```

### 4. Test the Connection

1. Restart your application
2. Go to Settings
3. Click **"🔗 Connect Airtable Account"**
4. Authorize the integration
5. Select bases to share

---

## Production Deployment

### 1. Update Environment Variables

Replace `localhost:8000` with your production URL:

```env
APP_URL=https://your-domain.com

# Update all callback URLs accordingly
```

### 2. Update OAuth App Settings

Go back to each platform and add your production redirect URLs:

- **Notion**: `https://your-domain.com/api/oauth/notion/callback`
- **Google**: `https://your-domain.com/api/oauth/google/callback`
- **Airtable**: `https://your-domain.com/api/oauth/airtable/callback`

### 3. SSL/HTTPS Required

All OAuth providers require HTTPS in production. Ensure you have:
- Valid SSL certificate
- HTTPS enabled on your domain

---

## Testing OAuth Flows

### Test Each Provider

```bash
# Start your application
python main.py

# Test endpoints
curl http://localhost:8000/api/oauth/status

# Should return:
# {
#   "notion_available": true,
#   "google_available": true,
#   "airtable_available": true
# }
```

### Manual Testing

1. Open Settings page
2. Verify OAuth buttons are visible
3. Click each connect button
4. Complete authorization flow
5. Verify connection status updates

---

## Troubleshooting

### OAuth Button Not Showing

**Problem**: OAuth connect buttons don't appear

**Solution**:
- Check that OAuth credentials are set in `.env`
- Restart the application
- Check `/api/oauth/status` endpoint

### Redirect URI Mismatch

**Problem**: Error about invalid redirect URI

**Solution**:
- Ensure redirect URI in OAuth app matches exactly
- Include the full callback path
- Check for trailing slashes
- Verify HTTP vs HTTPS

### Token Not Saving

**Problem**: OAuth completes but connection not saved

**Solution**:
- Check application logs for errors
- Verify database is writable
- Check encryption key exists (`encryption.key`)
- Ensure Settings table has OAuth columns

### Can't Refresh Google Token

**Problem**: Google access token expires

**Solution**:
- Ensure you're requesting `offline` access
- Check that refresh token was saved
- Verify Google OAuth consent screen settings

### Notion Integration Not Working

**Problem**: Can't access databases after OAuth

**Solution**:
- Share databases explicitly with the integration
- Check integration has correct capabilities
- Verify integration is **public** not internal

---

## Security Considerations

### Token Storage

- All OAuth tokens are encrypted using Fernet
- Encryption key stored in `encryption.key`
- **Backup this file securely**
- Never commit to version control

### Permissions

OAuth provides granular permissions:

- **Notion**: Database-specific access
- **Google**: Sheets-only access (not full Drive)
- **Airtable**: Base-specific access

### Revoking Access

Users can disconnect at any time:
1. Click "Disconnect" button in Settings
2. Or revoke from the platform:
   - Notion: Workspace settings → Integrations
   - Google: myaccount.google.com/permissions
   - Airtable: Account → Connected apps

---

## Development Tips

### Using ngrok for Development

```bash
# Install ngrok
npm install -g ngrok
# or download from https://ngrok.com

# Start tunnel
ngrok http 8000

# Use the HTTPS URL in your .env
APP_URL=https://abc123.ngrok.io
```

### Testing Multiple Accounts

1. Use different OAuth apps for dev/prod
2. Or use browser incognito mode
3. Or use different browsers

### Debugging OAuth Flows

Enable detailed logging:

```python
# In main.py
logging.basicConfig(level=logging.DEBUG)
```

Check logs for:
- Authorization requests
- Token exchanges
- User info requests
- Token storage

---

## Migration from Manual API Keys

### For Existing Users

OAuth and manual API keys can coexist:

1. **OAuth takes priority** - If user connects via OAuth, that token is used
2. **Fallback to manual** - If no OAuth connection, manual API key is used
3. **Separate display** - Both methods shown in Settings UI

### Migrating Users

1. Keep manual API key functionality
2. Add prominent OAuth buttons
3. Guide users to connect via OAuth
4. Eventually deprecate manual entry (optional)

---

## Advanced Configuration

### Custom Scopes

Modify scopes in `oauth_handlers.py`:

```python
# Google example
oauth.register(
    name='google',
    client_kwargs={
        'scope': 'openid email profile https://www.googleapis.com/auth/spreadsheets'
    }
)
```

### Custom Callback Handling

Add custom logic in OAuth callbacks:

```python
@app.get("/api/oauth/notion/callback")
async def notion_callback(request: Request, db: Session = Depends(get_db)):
    # Custom logic here
    token = await oauth.notion.authorize_access_token(request)
    # Store additional data, send notifications, etc.
```

### Multi-Tenant Support

The system is ready for multi-user:

```python
# In Settings model
user_id = Column(String(100), default="default", index=True)

# Just change "default" to actual user ID
settings = db.query(Settings).filter(Settings.user_id == user_id).first()
```

---

## API Reference

### OAuth Endpoints

```
GET  /api/oauth/status
GET  /api/oauth/notion/authorize
GET  /api/oauth/notion/callback
GET  /api/oauth/google/authorize
GET  /api/oauth/google/callback
GET  /api/oauth/airtable/authorize
GET  /api/oauth/airtable/callback
DELETE /api/oauth/{service}/disconnect
```

### Response Examples

**Status Endpoint**:
```json
{
  "notion_available": true,
  "google_available": true,
  "airtable_available": false
}
```

**Settings with OAuth**:
```json
{
  "notion_oauth_connected": true,
  "notion_workspace_name": "My Workspace",
  "google_oauth_connected": true,
  "google_user_email": "user@gmail.com",
  "airtable_oauth_connected": false
}
```

---

## FAQ

**Q: Do I need to set up OAuth?**  
A: No, manual API entry still works. OAuth is optional but recommended for better UX.

**Q: Can users use both OAuth and manual API keys?**  
A: Yes, but OAuth takes priority if both are configured.

**Q: What happens if OAuth token expires?**  
A: Google tokens auto-refresh. Notion and Airtable tokens are long-lived. Users can reconnect if needed.

**Q: Is OAuth more secure than API keys?**  
A: Yes, OAuth provides:
- Granular permissions
- Revokable access
- No long-lived credentials
- Encrypted token storage

**Q: Can I disable manual API entry?**  
A: Yes, hide the manual sections in `settings.html` if you want OAuth-only.

---

## Support

For issues:
1. Check application logs
2. Verify OAuth app configuration
3. Test callback URLs manually
4. Check encryption key exists
5. Review platform-specific documentation:
   - [Notion OAuth Docs](https://developers.notion.com/docs/authorization)
   - [Google OAuth Docs](https://developers.google.com/identity/protocols/oauth2)
   - [Airtable OAuth Docs](https://airtable.com/developers/web/api/oauth-reference)

