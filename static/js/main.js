/**
 * HealthAI Nexus - Core Frontend Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    initChatbot();
    initUIInteractions();
});

/**
 * AI Chatbot Logic
 */
function initChatbot() {
    const chatToggle = document.getElementById('chat-toggle');
    const chatWindow = document.getElementById('chat-window');
    const chatClose = document.getElementById('chat-close');
    const chatInput = document.getElementById('chat-input');
    const chatSend = document.getElementById('chat-send');
    const chatMessages = document.getElementById('chat-messages');

    if (!chatToggle) return;

    chatToggle.onclick = () => {
        chatWindow.classList.toggle('hidden');
    };

    chatClose.onclick = () => {
        chatWindow.classList.add('hidden');
    };

    const sendMessage = () => {
        const text = chatInput.value.trim();
        if (!text) return;

        appendMessage(text, 'user');
        chatInput.value = '';

        // Simulate AI Thinking
        setTimeout(() => {
            let response = "I'm not sure about that. Please consult your doctor for medical advice.";
            const lowerText = text.toLowerCase();

            if (lowerText.includes('appointment')) {
                response = "You can book an appointment directly from your dashboard under 'Book Appointment'.";
            } else if (lowerText.includes('report') || lowerText.includes('record')) {
                response = "Your medical records are available in the 'My Records' section of your portal.";
            } else if (lowerText.includes('hello') || lowerText.includes('hi')) {
                response = "Hello! How can I assist you with your health journey today?";
            } else if (lowerText.includes('doctor')) {
                response = "Our specialists are available for booking. Please check the doctor list on your dashboard.";
            }

            appendMessage(response, 'ai');
        }, 600);
    };

    chatSend.onclick = sendMessage;
    chatInput.onkeypress = (e) => {
        if (e.key === 'Enter') sendMessage();
    };

    function appendMessage(text, sender) {
        const div = document.createElement('div');
        div.className = sender === 'user' 
            ? 'bg-indigo-600 text-white p-3 rounded-lg self-end max-w-[80%] ml-auto mb-2' 
            : 'bg-gray-100 text-gray-700 p-3 rounded-lg self-start max-w-[80%] mb-2';
        div.innerText = text;
        chatMessages.appendChild(div);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
}

    // Helper to export any HTML table to CSV
    window.exportTableToCSV = function(tableId) {
        const table = document.getElementById(tableId);
        if (!table) return;
        
        let csv = [];
        const rows = table.querySelectorAll("tr");
        
        for (let i = 0; i < rows.length; i++) {
            const row = [], cols = rows[i].querySelectorAll("td, th");
            for (let j = 0; j < cols.length; j++) 
                row.push('"' + cols[j].innerText.trim() + '"');
            csv.push(row.join(","));
        }
        
        const csvFile = new Blob([csv.join("\\n")], { type: "text/csv" });
        const downloadLink = document.createElement("a");
        downloadLink.download = `export_${new Date().getTime()}.csv`;
        downloadLink.href = window.URL.createObjectURL(csvFile);
        downloadLink.style.display = "none";
        document.body.appendChild(downloadLink);
        downloadLink.click();
        document.body.removeChild(downloadLink);
    };
