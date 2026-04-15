// API endpoints
const API_BASE = 'http://localhost:5000/api';

// DOM elements
const generateBtn = document.getElementById('generateBtn');
const previewBtn = document.getElementById('previewBtn');
const loadingModal = document.getElementById('loadingModal');
const toast = document.getElementById('toast');
const historyList = document.getElementById('historyList');
const totalDigestsEl = document.getElementById('totalDigests');
const lastGeneratedEl = document.getElementById('lastGenerated');

// Load history on page load
document.addEventListener('DOMContentLoaded', () => {
    loadHistory();
    loadStatus();
    
    // Smooth scrolling for navigation
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const targetId = link.getAttribute('href');
            const target = document.querySelector(targetId);
            if (target) {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });
});

// Generate digest
generateBtn.addEventListener('click', async () => {
    loadingModal.style.display = 'flex';
    
    try {
        const response = await fetch(`${API_BASE}/generate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('✅ Digest generated successfully!', 'success');
            loadHistory();
            loadStatus();
            
            // Auto download after 1 second
            setTimeout(() => {
                window.open(data.pdf_url, '_blank');
            }, 1000);
        } else {
            showToast('❌ ' + data.message, 'error');
        }
    } catch (error) {
        showToast('❌ Error: ' + error.message, 'error');
    } finally {
        loadingModal.style.display = 'none';
    }
});

// Preview latest digest
previewBtn.addEventListener('click', async () => {
    try {
        const response = await fetch(`${API_BASE}/preview`);
        if (response.ok) {
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            window.open(url, '_blank');
            URL.revokeObjectURL(url);
        } else {
            showToast('No digest found. Generate one first!', 'error');
        }
    } catch (error) {
        showToast('Error: ' + error.message, 'error');
    }
});

// Load history
async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE}/history`);
        const data = await response.json();
        
        if (data.history && data.history.length > 0) {
            historyList.innerHTML = data.history.map(item => `
                <div class="history-item">
                    <div class="history-info">
                        <span class="history-filename">${item.filename}</span>
                        <span class="history-date">${item.date} • ${item.size}</span>
                    </div>
                    <a href="${API_BASE}/download/${item.filename}" class="download-btn">Download</a>
                </div>
            `).join('');
        } else {
            historyList.innerHTML = `
                <div class="empty-state">
                    <p>No digests generated yet</p>
                    <p class="empty-sub">Click "Generate Today's Digest" to get started</p>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// Load status
async function loadStatus() {
    try {
        const response = await fetch(`${API_BASE}/status`);
        const data = await response.json();
        
        totalDigestsEl.textContent = data.total_digests;
        lastGeneratedEl.textContent = data.last_generated;
    } catch (error) {
        console.error('Error loading status:', error);
    }
}

// Show toast notification
function showToast(message, type = 'success') {
    toast.textContent = message;
    toast.style.background = type === 'success' ? 'var(--success)' : 'var(--danger)';
    toast.classList.add('show');
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// Update active nav link on scroll
window.addEventListener('scroll', () => {
    const sections = document.querySelectorAll('section');
    const navLinks = document.querySelectorAll('.nav-link');
    
    let current = '';
    sections.forEach(section => {
        const sectionTop = section.offsetTop;
        const sectionHeight = section.clientHeight;
        if (scrollY >= sectionTop - 200) {
            current = section.getAttribute('id');
        }
    });
    
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === `#${current}`) {
            link.classList.add('active');
        }
    });
});