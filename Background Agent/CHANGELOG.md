# Changelog

## [1.1.0] - Settings UI for API Keys

### Added

#### Settings Management System
- **Settings Database Model** (`models/settings.py`)
  - Stores API keys with encryption (Fernet)
  - User-level configuration support
  - Automatic encryption key generation
  - Secure encryption/decryption methods

#### API Endpoints
- `GET /api/settings` - Get settings (without exposing keys)
- `GET /api/settings/keys` - Get settings with decrypted keys (for settings page)
- `PUT /api/settings` - Update API keys
- `DELETE /api/settings` - Clear all API keys
- Helper function `get_user_api_keys()` for retrieving decrypted keys

#### User Interface
- **Settings Page** (`static/settings.html`)
  - Clean, user-friendly interface
  - Separate sections for Notion, Airtable, and Google Sheets
  - Password field toggle (show/hide)
  - Status indicators (configured/not configured)
  - Comprehensive help documentation
  - Test connections feature
  - Clear all settings option

- **Settings JavaScript** (`static/settings.js`)
  - Load and display current settings
  - Save settings with validation
  - Test API key formats
  - Toggle password visibility
  - Real-time status updates
  - Notification system

- **Navigation**
  - Settings button added to main dashboard
  - Settings route (`/settings`)
  - Easy navigation between pages

#### Updated Exporters
- **NotionExporter**: Now accepts `api_token` parameter
- **AirtableExporter**: Now accepts `api_key` parameter
- **SheetsExporter**: Now accepts `credentials_json` parameter
- All exporters fall back to `.env` configuration if no parameter provided

#### Export Flow
- Export endpoints now retrieve user's API keys from database
- Clear error messages when API keys are not configured
- Guides users to Settings page when keys are missing

#### Security Features
- **Encryption**: All API keys encrypted with Fernet (symmetric encryption)
- **Local Storage**: Keys stored in local SQLite database
- **No External Access**: Keys never transmitted to external servers
- **Encryption Key**: Auto-generated and stored in `encryption.key`
- **Gitignore**: Encryption key excluded from version control

#### Documentation
- **SETTINGS_GUIDE.md**: Comprehensive guide for API key configuration
  - Step-by-step instructions for each service
  - Troubleshooting section
  - Security best practices
  - Privacy information

- **Updated README.md**
  - Added Settings feature to features list
  - Updated installation instructions
  - Added link to Settings guide
  - Noted that Settings UI is now the recommended way to configure keys

#### Styling
- Added comprehensive CSS for Settings page
- Status badges (configured/not configured)
- Help boxes with contextual information
- Responsive design for mobile devices
- Toggle visibility buttons for password fields
- Button groups and form sections
- Help text styling

### Dependencies Added
- `cryptography==41.0.7` - For API key encryption

### Changed
- Export functions now prioritize user-configured API keys over `.env` settings
- `.env` configuration maintained for backwards compatibility
- Main dashboard now includes Settings navigation link

### Technical Details

#### Database Schema
```sql
CREATE TABLE settings (
    id INTEGER PRIMARY KEY,
    notion_token TEXT,           -- Encrypted
    airtable_api_key TEXT,       -- Encrypted
    google_credentials TEXT,     -- Encrypted
    user_id VARCHAR(100),        -- For multi-user support
    created_at DATETIME,
    updated_at DATETIME
);
```

#### Encryption
- Uses Fernet (symmetric encryption) from cryptography library
- Encryption key stored in `encryption.key`
- Keys encrypted before storage, decrypted on retrieval
- Safe for local database storage

#### API Flow
1. User enters API keys in Settings UI
2. Keys are encrypted and stored in database
3. When exporting, keys are retrieved and decrypted
4. Exporter receives decrypted key as parameter
5. Export proceeds with user's credentials

### Migration Notes
- Existing `.env` configurations continue to work
- No breaking changes to existing functionality
- Settings UI is optional but recommended
- Users can migrate from `.env` to Settings UI gradually

### Security Considerations
- Encryption key (`encryption.key`) must be kept secure
- If encryption key is lost, stored API keys cannot be recovered
- Backup encryption key separately from database
- Keys are encrypted at rest but decrypted in memory during use
- Consider file permissions for `encryption.key`

### Future Enhancements
- Multi-user authentication and per-user settings
- API key expiration and rotation reminders
- Audit log for API key usage
- Additional integration options
- Encrypted backup/export of settings

---

## [1.0.0] - Initial Release

### Features
- Universal web scraping system
- Multiple scraping strategies (API, Sitemap, HTML)
- Intelligent product data extraction
- Export to Excel, CSV, Notion, Airtable, Google Sheets
- Web-based UI
- RESTful API
- Background job processing
- SQLite database with SQLAlchemy ORM
- Comprehensive documentation

