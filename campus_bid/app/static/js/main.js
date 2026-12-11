// Get CSRF token from meta tag
const csrfToken = document.querySelector('meta[name="csrf-token"]').getAttribute('content');

// Bid Form Handling
document.addEventListener('DOMContentLoaded', function() {
    const bidForms = document.querySelectorAll('.bid-form');
    
    bidForms.forEach(form => {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const submitButton = form.querySelector('button[type="submit"]');
            const amountInput = form.querySelector('input[name="amount"]');
            const stallId = form.getAttribute('data-stall-id');
            
            // Validate amount
            const amount = parseFloat(amountInput.value);
            const minAmount = parseFloat(amountInput.getAttribute('min'));
            
            if (isNaN(amount) || amount < minAmount) {
                showAlert('danger', `Bid amount must be at least ₹${minAmount.toLocaleString('en-IN', {
                    minimumFractionDigits: 2,
                    maximumFractionDigits: 2
                })}`);
                return;
            }
            
            // Disable the submit button while processing
            submitButton.disabled = true;
            submitButton.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Placing bid...';
            
            try {
                const formData = new FormData(form);
                formData.append('csrf_token', csrfToken);
                
                const response = await fetch(form.action, {
                    method: 'POST',
                    body: formData,
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest',
                        'X-CSRFToken': csrfToken
                    }
                });
                
                const data = await response.json();
                
                if (response.ok && data.success) {
                    showAlert('success', data.message);
                    amountInput.value = ''; // Clear the input on success
                    updateBidHistory(stallId);
                    
                    // Update stall status if needed
                    const stallCard = document.querySelector(`#stall-${stallId}`);
                    const statusBadge = stallCard.querySelector('.status-badge');
                    if (statusBadge.textContent.trim().toLowerCase() === 'available') {
                        statusBadge.className = 'badge bg-warning status-badge';
                        statusBadge.textContent = 'Ongoing';
                    }
                } else {
                    showAlert('danger', data.message || 'An error occurred while placing the bid');
                }
            } catch (error) {
                console.error('Error:', error);
                showAlert('danger', 'An error occurred while placing the bid. Please try again.');
            } finally {
                // Re-enable the submit button
                submitButton.disabled = false;
                submitButton.textContent = 'Place Bid';
            }
        });
    });
});

// Alert Helper
function showAlert(type, message) {
    // Remove any existing alerts
    const existingAlerts = document.querySelectorAll('.alert');
    existingAlerts.forEach(alert => alert.remove());
    
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed top-0 start-50 translate-middle-x mt-3`;
    alertDiv.style.zIndex = '1050';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    // Auto dismiss after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentElement) {
            alertDiv.remove();
        }
    }, 5000);
}

// Update Bid History
async function updateBidHistory(stallId) {
    try {
        const response = await fetch(`/stall/${stallId}/bids`, {
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': csrfToken
            }
        });
        
        if (!response.ok) {
            throw new Error('Failed to fetch bid history');
        }
        
        const data = await response.json();
        const bidHistoryElement = document.querySelector(`#bid-history-${stallId}`);
        
        if (bidHistoryElement && data.bids) {
            const bidsList = data.bids.map(bid => `
                <div class="bid-item">
                    <span class="bid-amount">₹${parseFloat(bid.amount).toLocaleString('en-IN', {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2
                    })}</span>
                    <span class="bid-time">${new Date(bid.timestamp).toLocaleString()}</span>
                    ${bid.is_user_bid ? '<span class="badge bg-info">Your Bid</span>' : ''}
                </div>
            `).join('');
            
            const historyContent = bidsList || '<p class="text-muted">No bids yet</p>';
            bidHistoryElement.innerHTML = `
                <h5>Recent Bids</h5>
                ${historyContent}
            `;
        }
    } catch (error) {
        console.error('Error updating bid history:', error);
        showAlert('danger', 'Error updating bid history. Please refresh the page.');
    }
}

// Format currency input
document.addEventListener('DOMContentLoaded', function() {
    const amountInputs = document.querySelectorAll('input[name="amount"]');
    
    amountInputs.forEach(input => {
        // Set initial min value from data attribute
        const basePrice = parseFloat(input.getAttribute('min')) || 0;
        
        input.addEventListener('input', function(e) {
            // Remove any non-numeric characters except decimal point
            let value = this.value.replace(/[^\d.]/g, '');
            
            // Ensure only one decimal point
            const decimalPoints = value.match(/\./g);
            if (decimalPoints && decimalPoints.length > 1) {
                value = value.replace(/\.(?=.*\.)/g, '');
            }
            
            // Limit to two decimal places
            if (value.includes('.')) {
                const parts = value.split('.');
                value = parts[0] + '.' + (parts[1] || '').slice(0, 2);
            }
            
            // Ensure value is not less than base price
            const numValue = parseFloat(value) || 0;
            if (numValue < basePrice) {
                input.setCustomValidity(`Bid must be at least ₹${basePrice.toLocaleString('en-IN', {
                    minimumFractionDigits: 2,
                    maximumFractionDigits: 2
                })}`);
            } else {
                input.setCustomValidity('');
            }
            
            this.value = value;
        });
        
        // Show validation message on form submission
        input.form.addEventListener('submit', function(e) {
            if (input.validity.customError) {
                e.preventDefault();
                showAlert('danger', input.validationMessage);
            }
        });
    });
});

// Real-time Updates
let eventSource;

function connectToSSE() {
    if (typeof(EventSource) !== "undefined") {
        eventSource = new EventSource("/events");
        
        eventSource.onmessage = function(event) {
            const data = JSON.parse(event.data);
            handleRealtimeUpdate(data);
        };
        
        eventSource.onerror = function() {
            eventSource.close();
            setTimeout(connectToSSE, 5000); // Reconnect after 5 seconds
        };
    }
}

function handleRealtimeUpdate(data) {
    switch(data.type) {
        case 'new_bid':
            updateBidHistory(data.stall_id);
            if (data.current_user_outbid) {
                showAlert('warning', 'You have been outbid on a stall!');
            }
            break;
        case 'stall_allocated':
            showAlert('info', `Stall ${data.stall_name} has been allocated`);
            updateStallStatus(data.stall_id, 'allocated');
            break;
        case 'bid_accepted':
            showAlert('success', `Your bid for ${data.stall_name} has been accepted!`);
            break;
    }
}

// Update Stall Status
function updateStallStatus(stallId, status) {
    const stallElement = document.querySelector(`#stall-${stallId}`);
    if (stallElement) {
        const statusBadge = stallElement.querySelector('.status-badge');
        if (statusBadge) {
            statusBadge.className = `badge bg-${getStatusColor(status)} status-badge`;
            statusBadge.textContent = status.charAt(0).toUpperCase() + status.slice(1);
        }
    }
}

function getStatusColor(status) {
    switch(status) {
        case 'available':
            return 'success';
        case 'ongoing':
            return 'warning';
        case 'allocated':
            return 'secondary';
        default:
            return 'primary';
    }
}

// Initialize real-time updates if user is logged in
if (document.querySelector('.navbar-nav .nav-link').textContent.includes('Welcome')) {
    connectToSSE();
}
