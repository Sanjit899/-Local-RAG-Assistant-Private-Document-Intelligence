const API_BASE = "http://127.0.0.1:5000";

// ==============================
// LOAD HISTORY ON PAGE LOAD
// ==============================
window.onload = loadHistory;

async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE}/history`);
        const history = await response.json();

        const historyList = document.getElementById('historyList');
        if (!historyList) return;

        historyList.innerHTML = "";

        history.forEach(item => {
            const div = document.createElement('div');
            div.className = "history-item";

            // Show trimmed query
            div.innerText = item.query.length > 40
                ? item.query.substring(0, 40) + "..."
                : item.query;

            // Optional: click to reuse query
            div.onclick = () => {
                document.getElementById('queryInput').value = item.query;
            };

            historyList.appendChild(div);
        });

    } catch (e) {
        console.error("❌ Could not load history", e);
    }
}

// ==============================
// FILE UPLOAD
// ==============================
async function uploadFile() {
    const fileInput = document.getElementById('fileInput');
    const btn = document.getElementById('uploadBtn');

    if (!fileInput.files[0]) {
        alert("Please select a file!");
        return;
    }

    btn.innerText = "Processing...";
    btn.disabled = true;

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);

    try {
        const response = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        appendMessage('bot', data.message || data.error || "Upload completed");

    } catch (e) {
        appendMessage('bot', "❌ Error connecting to server.");
    }

    btn.innerText = "Upload PDF";
    btn.disabled = false;
}

// ==============================
// SEND QUERY (RAG CHAT)
// ==============================
async function sendQuery() {
    const input = document.getElementById('queryInput');
    const query = input.value.trim();

    if (!query) return;

    appendMessage('user', query);
    input.value = "";

    try {
        const response = await fetch(`${API_BASE}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query: query })
        });

        const data = await response.json();

        appendMessage('bot', data.answer || "No response from server");

        // 🔥 Refresh sidebar history
        loadHistory();

    } catch (e) {
        appendMessage('bot', "⚠️ The engine is busy or offline.");
    }
}

// ==============================
// APPEND CHAT MESSAGE
// ==============================
function appendMessage(sender, text) {
    const chatBox = document.getElementById('chatBox');
    if (!chatBox) return;

    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${sender}`;

    msgDiv.innerText = text;

    chatBox.appendChild(msgDiv);

    // Auto scroll to bottom
    chatBox.scrollTop = chatBox.scrollHeight;
}