let darkMode = true;

/* Auto-expand textarea */
function autoGrow(el) {
    el.style.height = "auto";
    el.style.height = el.scrollHeight + "px";
}

/* Enter key */
function handleEnter(e) {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        askAI();
    }
}

/* Theme toggle */
function toggleTheme() {
    document.body.classList.toggle("light");
    darkMode = !darkMode;
}

/* Typing animation */
function typeText(element, text) {
    element.innerHTML = "";
    let i = 0;
    const timer = setInterval(() => {
        element.innerHTML += text.charAt(i);
        i++;
        element.scrollIntoView({ behavior: "smooth", block: "end" });
        if (i >= text.length) clearInterval(timer);
    }, 15);
}

/* Main AI function */
async function askAI(voiceText = null) {
    const input = document.getElementById("queryInput");
    const chat = document.getElementById("chatArea");

    const question = voiceText || input.value.trim();
    if (!question) return;

    input.value = "";
    autoGrow(input);

    // User bubble
    const userDiv = document.createElement("div");
    userDiv.className = "user-bubble";
    userDiv.innerText = question;
    chat.appendChild(userDiv);

    // AI bubble
    const aiDiv = document.createElement("div");
    aiDiv.className = "ai-bubble";
    aiDiv.innerText = "Thinking…";
    chat.appendChild(aiDiv);

    chat.scrollTop = chat.scrollHeight;

    try {
        const res = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: question })
        });

        const data = await res.json();
        typeText(aiDiv, data.answer || "No response.");

    } catch {
        aiDiv.innerText = "❌ Failed to connect.";
    }
}

/* Voice input */
function startVoiceInput() {
    if (!("webkitSpeechRecognition" in window)) {
        alert("Voice input not supported");
        return;
    }

    const recog = new webkitSpeechRecognition();
    recog.lang = "en-IN";
    recog.start();

    recog.onresult = e => askAI(e.results[0][0].transcript);
}

