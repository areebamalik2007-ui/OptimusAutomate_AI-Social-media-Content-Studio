// Initialize Icons
lucide.createIcons();

const app = {
    currentView: 'landing-view',
    currentModule: 'dashboard-home',
    history: [],

    switchView(viewId, targetModule = null) {
        document.querySelectorAll('.view').forEach(el => el.classList.remove('active'));
        document.getElementById(viewId).classList.add('active');
        this.currentView = viewId;

        if (viewId === 'dashboard-view' && targetModule) {
            this.switchModule(targetModule);
        }
    },

    switchModule(moduleId) {
        // Update nav items
        document.querySelectorAll('.nav-item').forEach(el => {
            el.classList.remove('active');
            if (el.dataset.target === moduleId) {
                el.classList.add('active');
            }
        });

        // Update modules
        document.querySelectorAll('.module').forEach(el => el.classList.remove('active'));
        document.getElementById(moduleId).classList.add('active');

        // Update Title
        const titles = {
            'dashboard-home': 'Dashboard',
            'post-generator': 'Post Generator',
            'content-calendar': 'Content Calendar',
            'content-history': 'Content History',
            'analytics': 'Analytics',
            'settings': 'Settings'
        };
        document.getElementById('current-module-title').innerText = titles[moduleId] || 'Dashboard';
        
        this.currentModule = moduleId;
    },

    async generatePost() {
        const platform = document.getElementById('pg-platform').value;
        const topic = document.getElementById('pg-topic').value || 'Artificial Intelligence';
        const tone = document.getElementById('pg-tone').value;

        // UI State
        document.getElementById('pg-empty').classList.add('hidden');
        document.getElementById('pg-result').classList.add('hidden');
        document.getElementById('pg-loading').classList.remove('hidden');

        try {
            const response = await fetch('/api/generate-post', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ platform, topic, tone })
            });
            const data = await response.json();
            
            document.getElementById('pg-loading').classList.add('hidden');
            document.getElementById('pg-output-text').innerText = data.content;
            document.getElementById('pg-output-tags').innerText = data.tags;
            document.getElementById('pg-char-count').innerText = `${data.content.length + data.tags.length} chars`;
            document.getElementById('pg-result').classList.remove('hidden');

            this.addToHistory({
                type: 'Post',
                platform,
                topic,
                preview: data.content.substring(0, 50) + '...',
                date: new Date().toLocaleDateString()
            });
        } catch (error) {
            console.error('Error generating post:', error);
            alert('Failed to connect to the backend server. Make sure it is running!');
            document.getElementById('pg-loading').classList.add('hidden');
            document.getElementById('pg-empty').classList.remove('hidden');
        }
    },

    refinePost(action) {
        const textEl = document.getElementById('pg-output-text');
        let text = textEl.innerText;
        
        // Mock refinement logic
        if (action === 'shorter') {
            text = text.split('\n')[0] + "\n\nLet's discuss! 👇";
        } else if (action === 'add_emoji') {
            text += ' 🌟🔥💡';
        } else if (action === 'professional') {
            text = text.replace('Excited to share my thoughts on', 'I would like to offer an analysis regarding');
            text = text.replace('🚀', '');
            text = text.replace('👇', '');
        }

        textEl.innerText = text;
        const tags = document.getElementById('pg-output-tags').innerText;
        document.getElementById('pg-char-count').innerText = `${text.length + tags.length} chars`;
    },

    copyOutput() {
        const text = document.getElementById('pg-output-text').innerText;
        const tags = document.getElementById('pg-output-tags').innerText;
        navigator.clipboard.writeText(text + '\n\n' + tags).then(() => {
            alert('Copied to clipboard!');
        });
    },

    async generateCalendar() {
        const duration = document.getElementById('cal-duration').value;
        
        document.getElementById('cal-empty').classList.add('hidden');
        document.getElementById('cal-result').classList.add('hidden');
        document.getElementById('cal-loading').classList.remove('hidden');

        try {
            const response = await fetch('/api/generate-calendar', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ duration })
            });
            const data = await response.json();
            
            const tbody = document.getElementById('cal-table-body');
            tbody.innerHTML = '';
            
            data.calendar.forEach(item => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${item.day}</td>
                    <td><span class="chip" style="background: rgba(37,99,235,0.1); border:none;">${item.type}</span></td>
                    <td>${item.topic}</td>
                    <td>${item.suggestion}</td>
                `;
                tbody.appendChild(tr);
            });

            document.getElementById('cal-loading').classList.add('hidden');
            document.getElementById('cal-result').classList.remove('hidden');
            
            this.addToHistory({
                type: 'Calendar',
                platform: 'Multiple',
                topic: `${duration}-Day Content Plan`,
                preview: 'Generated full schedule...',
                date: new Date().toLocaleDateString()
            });
        } catch (error) {
            console.error('Error generating calendar:', error);
            alert('Failed to connect to the backend server. Make sure it is running!');
            document.getElementById('cal-loading').classList.add('hidden');
            document.getElementById('cal-empty').classList.remove('hidden');
        }
    },

    addToHistory(item) {
        this.history.unshift(item);
        this.renderHistory();
    },

    renderHistory() {
        const list = document.getElementById('history-list');
        if (this.history.length === 0) return;
        
        list.innerHTML = '';
        this.history.forEach((item, index) => {
            const div = document.createElement('div');
            div.className = 'history-item';
            div.innerHTML = `
                <div class="history-content">
                    <h4>[${item.platform}] ${item.topic}</h4>
                    <p>${item.preview}</p>
                    <small class="text-muted">${item.date} • ${item.type}</small>
                </div>
                <div class="history-actions">
                    <button class="btn btn-sm btn-outline">View</button>
                </div>
            `;
            list.appendChild(div);
        });
    }
};

// Auto switch to landing page on load
document.addEventListener('DOMContentLoaded', () => {
    app.switchView('dashboard-view', 'post-generator');
    // Hide the landing page completely
    const landingView = document.getElementById('landing-view');
    if (landingView) landingView.remove();
});
