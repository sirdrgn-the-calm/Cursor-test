// API Base URL
const API_BASE = '';

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    loadJobs();
    loadProducts();
    
    // Set up form handler
    document.getElementById('scrapeForm').addEventListener('submit', handleScrapeSubmit);
    
    // Auto-refresh every 5 seconds if there are running jobs
    setInterval(autoRefresh, 5000);
});

// Handle scrape form submission
async function handleScrapeSubmit(e) {
    e.preventDefault();
    
    const url = document.getElementById('url').value;
    const strategy = document.getElementById('strategy').value;
    const maxProducts = parseInt(document.getElementById('maxProducts').value);
    
    try {
        const response = await fetch(`${API_BASE}/api/scrape`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                url: url,
                strategy: strategy,
                max_products: maxProducts
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            showNotification('Scraping job started successfully!', 'success');
            document.getElementById('scrapeForm').reset();
            loadJobs();
        } else {
            throw new Error('Failed to start scraping job');
        }
    } catch (error) {
        showNotification('Error starting scraping job: ' + error.message, 'error');
    }
}

// Load jobs
async function loadJobs() {
    try {
        const response = await fetch(`${API_BASE}/api/jobs?limit=50`);
        const data = await response.json();
        
        const jobsList = document.getElementById('jobsList');
        
        if (data.jobs.length === 0) {
            jobsList.innerHTML = '<p class="loading">No jobs yet. Start a scraping job above!</p>';
            return;
        }
        
        jobsList.innerHTML = data.jobs.map(job => `
            <div class="job-item">
                <div class="job-header">
                    <div>
                        <div class="job-url">${job.domain || job.url}</div>
                        <div class="job-meta">
                            Strategy: ${job.strategy || 'N/A'} | 
                            Products: ${job.products_found || 0} | 
                            Started: ${formatDate(job.started_at)}
                        </div>
                    </div>
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <span class="status status-${job.status}">${job.status}</span>
                        <button onclick="deleteJob(${job.id})" class="btn btn-danger">Delete</button>
                    </div>
                </div>
                ${job.error_message ? `<div style="color: red; font-size: 14px; margin-top: 10px;">Error: ${job.error_message}</div>` : ''}
            </div>
        `).join('');
    } catch (error) {
        document.getElementById('jobsList').innerHTML = 
            '<p class="loading">Error loading jobs</p>';
    }
}

// Load products
async function loadProducts() {
    try {
        const response = await fetch(`${API_BASE}/api/products?limit=50`);
        const data = await response.json();
        
        const productsList = document.getElementById('productsList');
        
        if (data.products.length === 0) {
            productsList.innerHTML = '<p class="loading">No products yet. Start scraping to see products here!</p>';
            return;
        }
        
        productsList.innerHTML = data.products.map(product => {
            const image = product.images && product.images.length > 0 ? product.images[0] : '';
            const price = formatPrice(product.price, product.currency);
            const salePrice = product.sale_price ? formatPrice(product.sale_price, product.currency) : null;
            
            return `
                <div class="product-item">
                    ${image ? `<img src="${image}" alt="${product.name}" class="product-image" onerror="this.style.display='none'">` : ''}
                    <div class="product-name">${product.name || 'Unnamed Product'}</div>
                    <div class="product-price">
                        ${salePrice ? `
                            <span style="text-decoration: line-through; color: #999; font-size: 18px; margin-right: 10px;">${price}</span>
                            <span>${salePrice}</span>
                            ${product.discount_percentage ? `<span style="background: #dc3545; color: white; padding: 4px 8px; border-radius: 4px; font-size: 14px; margin-left: 10px;">-${product.discount_percentage}%</span>` : ''}
                        ` : price}
                    </div>
                    ${product.description ? `<div class="product-description">${product.description}</div>` : ''}
                    <div class="product-meta">
                        ${product.brand ? `<span><strong>Brand:</strong> ${product.brand}</span>` : ''}
                        ${product.sku ? `<span><strong>SKU:</strong> ${product.sku}</span>` : ''}
                        ${product.in_stock ? `<span><strong>Stock:</strong> ${product.in_stock}</span>` : ''}
                        ${product.rating ? `<span><strong>Rating:</strong> ${product.rating} ⭐</span>` : ''}
                        ${product.source_domain ? `<span><strong>Source:</strong> ${product.source_domain}</span>` : ''}
                    </div>
                    <div style="margin-top: 10px;">
                        <a href="${product.url}" target="_blank" class="btn btn-secondary" style="display: inline-block; text-decoration: none;">View Product</a>
                        <button onclick="deleteProduct(${product.id})" class="btn btn-danger" style="margin-left: 10px;">Delete</button>
                    </div>
                </div>
            `;
        }).join('');
    } catch (error) {
        document.getElementById('productsList').innerHTML = 
            '<p class="loading">Error loading products</p>';
    }
}

// Refresh functions
function refreshJobs() {
    loadJobs();
}

function autoRefresh() {
    // Check if there are running jobs
    const runningJobs = document.querySelectorAll('.status-running, .status-pending');
    if (runningJobs.length > 0) {
        loadJobs();
        loadProducts();
    }
}

// Delete job
async function deleteJob(jobId) {
    if (!confirm('Are you sure you want to delete this job and all its products?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/api/jobs/${jobId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            showNotification('Job deleted successfully', 'success');
            loadJobs();
            loadProducts();
        } else {
            throw new Error('Failed to delete job');
        }
    } catch (error) {
        showNotification('Error deleting job: ' + error.message, 'error');
    }
}

// Delete product
async function deleteProduct(productId) {
    if (!confirm('Are you sure you want to delete this product?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/api/products/${productId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            showNotification('Product deleted successfully', 'success');
            loadProducts();
        } else {
            throw new Error('Failed to delete product');
        }
    } catch (error) {
        showNotification('Error deleting product: ' + error.message, 'error');
    }
}

// Export functions
async function exportProducts(format) {
    try {
        const response = await fetch(`${API_BASE}/api/export`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ format: format })
        });
        
        if (response.ok) {
            const data = await response.json();
            if (data.filepath) {
                showNotification(`Exported to ${data.filepath}`, 'success');
            } else if (data.url) {
                showNotification(`Exported successfully! URL: ${data.url}`, 'success');
                window.open(data.url, '_blank');
            } else {
                showNotification(`Exported ${data.count || 0} products successfully`, 'success');
            }
        } else {
            const error = await response.json();
            throw new Error(error.detail || 'Export failed');
        }
    } catch (error) {
        showNotification('Error exporting: ' + error.message, 'error');
    }
}

function showExportModal(format) {
    const modal = document.getElementById('exportModal');
    const exportForm = document.getElementById('exportForm');
    
    let formHTML = '';
    
    if (format === 'notion') {
        formHTML = `
            <div class="form-group">
                <label for="notionDbId">Notion Database ID</label>
                <input type="text" id="notionDbId" placeholder="Enter Notion database ID" required>
            </div>
            <button onclick="exportToNotion()" class="btn btn-primary">Export to Notion</button>
        `;
    } else if (format === 'airtable') {
        formHTML = `
            <div class="form-group">
                <label for="airtableBaseId">Airtable Base ID</label>
                <input type="text" id="airtableBaseId" placeholder="Enter Airtable base ID" required>
            </div>
            <div class="form-group">
                <label for="airtableTable">Table Name</label>
                <input type="text" id="airtableTable" value="Products">
            </div>
            <button onclick="exportToAirtable()" class="btn btn-primary">Export to Airtable</button>
        `;
    } else if (format === 'sheets') {
        formHTML = `
            <div class="form-group">
                <label for="sheetsId">Google Sheets ID (optional)</label>
                <input type="text" id="sheetsId" placeholder="Leave empty to create new spreadsheet">
            </div>
            <button onclick="exportToSheets()" class="btn btn-primary">Export to Google Sheets</button>
        `;
    }
    
    exportForm.innerHTML = formHTML;
    modal.style.display = 'block';
}

function closeExportModal() {
    document.getElementById('exportModal').style.display = 'none';
}

async function exportToNotion() {
    const databaseId = document.getElementById('notionDbId').value;
    if (!databaseId) {
        showNotification('Please enter a Notion database ID', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/api/export`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                format: 'notion',
                notion_database_id: databaseId
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            showNotification(`Exported ${data.success || 0} products to Notion`, 'success');
            closeExportModal();
        } else {
            const error = await response.json();
            throw new Error(error.detail || 'Export failed');
        }
    } catch (error) {
        showNotification('Error exporting: ' + error.message, 'error');
    }
}

async function exportToAirtable() {
    const baseId = document.getElementById('airtableBaseId').value;
    const tableName = document.getElementById('airtableTable').value;
    
    if (!baseId) {
        showNotification('Please enter an Airtable base ID', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/api/export`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                format: 'airtable',
                airtable_base_id: baseId,
                airtable_table_name: tableName
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            showNotification(`Exported ${data.success || 0} products to Airtable`, 'success');
            closeExportModal();
        } else {
            const error = await response.json();
            throw new Error(error.detail || 'Export failed');
        }
    } catch (error) {
        showNotification('Error exporting: ' + error.message, 'error');
    }
}

async function exportToSheets() {
    const sheetsId = document.getElementById('sheetsId').value || null;
    
    try {
        const response = await fetch(`${API_BASE}/api/export`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                format: 'sheets',
                sheets_id: sheetsId
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            showNotification(`Exported successfully! Opening spreadsheet...`, 'success');
            if (data.url) {
                window.open(data.url, '_blank');
            }
            closeExportModal();
        } else {
            const error = await response.json();
            throw new Error(error.detail || 'Export failed');
        }
    } catch (error) {
        showNotification('Error exporting: ' + error.message, 'error');
    }
}

// Utility functions
function formatDate(dateString) {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleString();
}

function formatPrice(price, currency) {
    if (!price) return 'N/A';
    const currencySymbol = getCurrencySymbol(currency);
    return `${currencySymbol}${parseFloat(price).toFixed(2)}`;
}

function getCurrencySymbol(currency) {
    const symbols = {
        'USD': '$',
        'EUR': '€',
        'GBP': '£',
        'JPY': '¥',
        'INR': '₹'
    };
    return symbols[currency] || currency || '$';
}

function showNotification(message, type) {
    const notification = document.getElementById('notification');
    notification.textContent = message;
    notification.className = `notification ${type} show`;
    
    setTimeout(() => {
        notification.classList.remove('show');
    }, 5000);
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('exportModal');
    if (event.target === modal) {
        closeExportModal();
    }
}

