// Main Application Logic
document.addEventListener('DOMContentLoaded', () => {
    // 1. Initialize Dashboard Data
    initDashboard();

    // 2. Setup Navigation
    setupNavigation();

    // 3. Setup Notifications
    setupNotifications();
});

async function initDashboard() {
    const studentId = 1; // Hardcoded for this demo

    try {
        // Fetch Stats
        const statsRes = await fetch(`http://localhost:3000/api/student/${studentId}/stats`);
        const statsData = await statsRes.json();
        
        if (statsData.error) throw new Error(statsData.error);

        // Populate Stats
        document.getElementById('stat-attendance').textContent = `${statsData.stats.attendance}%`;
        document.getElementById('stat-grade').textContent = statsData.stats.overallGrade;
        document.getElementById('stat-homework').textContent = statsData.stats.pendingHomework;

        // Fetch Alerts
        const alertsRes = await fetch(`http://localhost:3000/api/student/${studentId}/alerts`);
        const alertsData = await alertsRes.json();

        // Populate Alerts
        const alertsContainer = document.getElementById('alerts-container');
        alertsContainer.innerHTML = ''; // Clear existing
        
        alertsData.forEach(alert => {
        let iconClass = 'fa-bell';
        if (alert.type === 'urgent') iconClass = 'fa-circle-exclamation';
        if (alert.type === 'success') iconClass = 'fa-check-circle';
        
        const alertHTML = `
            <li class="alert-item ${alert.type}">
                <div class="alert-icon"><i class="fa-solid ${iconClass}"></i></div>
                <div class="alert-content">
                    <h4>${alert.title}</h4>
                    <p>${alert.message}</p>
                    <span class="alert-time">${alert.time}</span>
                </div>
            </li>
        `;
        alertsContainer.insertAdjacentHTML('beforeend', alertHTML);
    });
    } catch (err) {
        console.error("Failed to fetch dashboard data:", err);
    }
}

function setupNavigation() {
    const navDashboard = document.getElementById('nav-dashboard');
    const navChat = document.getElementById('nav-chat');
    
    const dashboardView = document.getElementById('dashboard-view');
    const chatView = document.getElementById('chat-view');

    const btnOpenChat = document.getElementById('btn-open-chat');
    const aiPrompts = document.querySelectorAll('.ai-prompt');

    function switchToChat() {
        // Update nav
        document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
        navChat.classList.add('active');
        
        // Update views
        document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active'));
        chatView.classList.add('active');
    }

    function switchToDashboard() {
        document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
        navDashboard.classList.add('active');
        
        document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active'));
        dashboardView.classList.add('active');
    }

    navDashboard.addEventListener('click', (e) => {
        e.preventDefault();
        switchToDashboard();
    });

    navChat.addEventListener('click', (e) => {
        e.preventDefault();
        switchToChat();
    });

    btnOpenChat.addEventListener('click', () => {
        switchToChat();
    });

    // Make mini prompts clickable
    aiPrompts.forEach(prompt => {
        prompt.addEventListener('click', () => {
            switchToChat();
            // Optional: send the prompt text to the chatbot input
            const inputField = document.getElementById('chat-input');
            if(inputField) {
                // remove quotes
                inputField.value = prompt.textContent.replace(/"/g, '');
                // auto focus
                inputField.focus();
            }
        });
    });
}

function setupNotifications() {
    const btnNotify = document.getElementById('btn-notify-parent');
    if (!btnNotify) return;

    btnNotify.addEventListener('click', async () => {
        // Change button state
        const originalText = btnNotify.innerHTML;
        btnNotify.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Sending...';
        btnNotify.disabled = true;

        try {
            const response = await fetch('http://localhost:3000/api/notify', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    student_id: 1,
                    to_email: 'parent@example.com',
                    subject: 'EduGuard: Weekly Progress Update',
                    message: 'Hello! This is a simulated automated notification regarding your child\'s recent attendance and grade updates. Please login to the dashboard for more details.'
                })
            });

            const data = await response.json();
            
            if (response.ok) {
                alert('Success: ' + data.message);
            } else {
                alert('Error: ' + data.message);
            }
        } catch (error) {
            console.error('Error sending notification:', error);
            alert('Failed to send notification. Please check server logs.');
        } finally {
            // Restore button
            btnNotify.innerHTML = originalText;
            btnNotify.disabled = false;
        }
    });
}
