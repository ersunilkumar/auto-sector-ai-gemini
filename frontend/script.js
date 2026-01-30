const chatArea = document.getElementById("chatArea");

function addMessage(text, type) {
    const msg = document.createElement("div");
    msg.className = `message ${type}`;
    msg.innerText = text;
    chatArea.appendChild(msg);
    chatArea.scrollTop = chatArea.scrollHeight;
}

async function askAI(voiceQuery = null) {
    const input = document.getElementById("queryInput");
    const query = voiceQuery || input.value.trim();

    if (!query) return;

    addMessage(query, "user");
    input.value = "";

    addMessage("🤖 Thinking...", "ai");

    try {
        const res = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query })
        });

        const data = await res.json();

        // Remove thinking message
        chatArea.lastChild.remove();

        addMessage(data.answer || "No answer received.", "ai");

    } catch (err) {
        chatArea.lastChild.remove();
        addMessage("❌ Error connecting to AI service.", "ai");
    }
}

function handleEnter(e) {
    if (e.key === "Enter") {
        askAI();
    }
}

/* ---------- VOICE INPUT ---------- */
function startVoiceInput() {
    if (!("webkitSpeechRecognition" in window)) {
        alert("Voice input not supported in this browser.");
        return;
    }

    const recognition = new webkitSpeechRecognition();
    recognition.lang = "en-IN";
    recognition.start();

    recognition.onresult = (event) => {
        const text = event.results[0][0].transcript;
        askAI(text);
    };
}

