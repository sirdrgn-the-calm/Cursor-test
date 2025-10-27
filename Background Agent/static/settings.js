// API Base URL
const API_BASE = '';

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    loadSettings();
    loadOAuthStatus();
    checkOAuthCallback();
    
    // Set up form handler
    document.getElementById('settingsForm').addEventListener('submit', handleSettingsSubmit);
});

// Load current settings
async function loadSettings() {
    try {
        const response = await fetch(`${API_BASE}/api/settings/keys`);
        const data = await response.json();
        
        // Populate form fields (manual API keys)
        document.getElementById('notionToken').value = data.notion_token || '';
        document.getElementById('airtableKey').value = data.airtable_api_key || '';
        document.getElementById('googleCreds').value = data.google_credentials || '';
        
        // Update OAuth status displays
        updateOAuthStatus('notion', data.notion_oauth_connected, data.notion_workspace_name);
        updateOAuthStatus('airtable', data.airtable_oauth_connected, data.airtable_user_email);
        updateOAuthStatus('google', data.google_oauth_connected, data.google_user_email);
        
        // Update manual API key status indicators
        updateStatusBadge('notionManualStatus', data.has_notion_token);
        updateStatusBadge('airtableManualStatus', data.has_airtable_key);
        updateStatusBadge('googleManualStatus', data.has_google_credentials);
        
    } catch (error) {
        showNotification('Error loading settings: ' + error.message, 'error');
    }
}

// Load OAuth availability status
async function loadOAuthStatus() {
    try {
        const response = await fetch(`${API_BASE}/api/oauth/status`);
        const data = await response.json();
        
        // Hide OAuth sections if not configured
        if (!data.notion_available) {
            document.querySelector('#notionConnectBtn').closest('.oauth-section').style.display = 'none';
        }
        if (!data.airtable_available) {
            document.querySelector('#airtableConnectBtn').closest('.oauth-section').style.display = 'none';
        }
        if (!data.google_available) {
            document.querySelector('#googleConnectBtn').closest('.oauth-section').style.display = 'none';
        }
    } catch (error) {
        console.log('OAuth not configured', error);
    }
}

// Check if we're returning from OAuth callback
function checkOAuthCallback() {
    const urlParams = new URLSearchParams(window.location.search);
    
    if (urlParams.get('notion') === 'success') {
        showNotification('Notion account connected successfully!', 'success');
        loadSettings();
        // Clean URL
        window.history.replaceState({}, document.title, window.location.pathname);
    } else if (urlParams.get('notion') === 'error') {
        showNotification('Failed to connect Notion account. Please try again.', 'error');
        window.history.replaceState({}, document.title, window.location.pathname);
    }
    
    if (urlParams.get('google') === 'success') {
        showNotification('Google account connected successfully!', 'success');
        loadSettings();
        window.history.replaceState({}, document.title, window.location.pathname);
    } else if (urlParams.get('google') === 'error') {
        showNotification('Failed to connect Google account. Please try again.', 'error');
        window.history.replaceState({}, document.title, window.location.pathname);
    }
    
    if (urlParams.get('airtable') === 'success') {
        showNotification('Airtable account connected successfully!', 'success');
        loadSettings();
        window.history.replaceState({}, document.title, window.location.pathname);
    } else if (urlParams.get('airtable') === 'error') {
        showNotification('Failed to connect Airtable account. Please try again.', 'error');
        window.history.replaceState({}, document.title, window.location.pathname);
    }
}

// Update OAuth status display
function updateOAuthStatus(service, connected, identifier) {
    const statusDiv = document.getElementById(`${service}OAuthStatus`);
    const connectBtn = document.getElementById(`${service}ConnectBtn`);
    const disconnectBtn = document.getElementById(`${service}DisconnectBtn`);
    
    if (connected) {
        statusDiv.innerHTML = `
            <div class="oauth-connected">
                <span class="status-badge configured">✓ Connected</span>
                ${identifier ? `<span class="oauth-identifier">${identifier}</span>` : ''}
            </div>
        `;
        connectBtn.style.display = 'none';
        disconnectBtn.style.display = 'inline-block';
    } else {
        statusDiv.innerHTML = '';
        connectBtn.style.display = 'inline-block';
        disconnectBtn.style.display = 'none';
    }
}

// OAuth connection functions
function connectNotion() {
    window.location.href = `${API_BASE}/api/oauth/notion/authorize`;
}

function connectGoogle() {
    window.location.href = `${API_BASE}/api/oauth/google/authorize`;
}

function connectAirtable() {
    window.location.href = `${API_BASE}/api/oauth/airtable/authorize`;
}

// Disconnect OAuth service
async function disconnectService(service) {
    if (!confirm(`Are you sure you want to disconnect your ${service} account?`)) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/api/oauth/${service}/disconnect`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            showNotification(`${service.charAt(0).toUpperCase() + service.slice(1)} disconnected successfully`, 'success');
            loadSettings();
        } else {
            throw new Error('Failed to disconnect');
        }
    } catch (error) {
        showNotification(`Error disconnecting ${service}: ` + error.message, 'error');
    }
}

// Handle settings form submission
async function handleSettingsSubmit(e) {
    e.preventDefault();
    
    const notionToken = document.getElementById('notionToken').value.trim();
    const airtableKey = document.getElementById('airtableKey').value.trim();
    const googleCreds = document.getElementById('googleCreds').value.trim();
    
    // Validate Google credentials if provided
    if (googleCreds) {
        try {
            JSON.parse(googleCreds);
        } catch (error) {
            showNotification('Invalid Google credentials JSON format', 'error');
            return;
        }
    }
    
    try {
        const response = await fetch(`${API_BASE}/api/settings`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                notion_token: notionToken || null,
                airtable_api_key: airtableKey || null,
                google_credentials: googleCreds || null
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            showNotification('Settings saved successfully!', 'success');
            
            // Update status indicators
            updateStatusBadge('notionStatus', data.settings.has_notion_token);
            updateStatusBadge('airtableStatus', data.settings.has_airtable_key);
            updateStatusBadge('googleStatus', data.settings.has_google_credentials);
        } else {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to save settings');
        }
    } catch (error) {
        showNotification('Error saving settings: ' + error.message, 'error');
    }
}

// Clear all settings
async function clearSettings() {
    if (!confirm('Are you sure you want to clear all API keys? This cannot be undone.')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/api/settings`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            showNotification('All settings cleared', 'success');
            
            // Clear form
            document.getElementById('notionToken').value = '';
            document.getElementById('airtableKey').value = '';
            document.getElementById('googleCreds').value = '';
            
            // Update status indicators
            updateStatusBadge('notionStatus', false);
            updateStatusBadge('airtableStatus', false);
            updateStatusBadge('googleStatus', false);
        } else {
            throw new Error('Failed to clear settings');
        }
    } catch (error) {
        showNotification('Error clearing settings: ' + error.message, 'error');
    }
}

// Test connections (basic validation)
async function testConnections() {
    const notionToken = document.getElementById('notionToken').value.trim();
    const airtableKey = document.getElementById('airtableKey').value.trim();
    const googleCreds = document.getElementById('googleCreds').value.trim();
    
    let results = [];
    
    // Test Notion
    if (notionToken) {
        if (notionToken.startsWith('secret_')) {
            results.push('✅ Notion token format looks valid');
        } else {
            results.push('⚠️ Notion token should start with "secret_"');
        }
    } else {
        results.push('⚪ Notion token not configured');
    }
    
    // Test Airtable
    if (airtableKey) {
        if (airtableKey.startsWith('pat')) {
            results.push('✅ Airtable key format looks valid');
        } else {
            results.push('⚠️ Airtable key should start with "pat"');
        }
    } else {
        results.push('⚪ Airtable key not configured');
    }
    
    // Test Google
    if (googleCreds) {
        try {
            const json = JSON.parse(googleCreds);
            if (json.type === 'service_account' && json.project_id && json.client_email) {
                results.push('✅ Google credentials format is valid');
                results.push(`📧 Service account email: ${json.client_email}`);
            } else {
                results.push('⚠️ Google credentials missing required fields');
            }
        } catch (error) {
            results.push('❌ Google credentials are not valid JSON');
        }
    } else {
        results.push('⚪ Google credentials not configured');
    }
    
    // Show results
    alert('Connection Test Results:\n\n' + results.join('\n\n') + '\n\nNote: This is a basic format check. Save settings and try exporting to fully test the connections.');
}

// Toggle password visibility
function togglePasswordVisibility(inputId) {
    const input = document.getElementById(inputId);
    const button = event.target;
    
    if (input.type === 'password') {
        input.type = 'text';
        button.textContent = '🙈 Hide';
    } else {
        input.type = 'password';
        button.textContent = '👁️ Show';
    }
}

// Update status badge
function updateStatusBadge(elementId, isConfigured) {
    const badge = document.getElementById(elementId);
    if (isConfigured) {
        badge.textContent = 'Configured ✓';
        badge.className = 'status-badge configured';
    } else {
        badge.textContent = 'Not Configured';
        badge.className = 'status-badge not-configured';
    }
}

// Show notification
function showNotification(message, type) {
    const notification = document.getElementById('notification');
    notification.textContent = message;
    notification.className = `notification ${type} show`;
    
    setTimeout(() => {
        notification.classList.remove('show');
    }, 5000);
}

