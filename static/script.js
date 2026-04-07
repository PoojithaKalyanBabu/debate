let recognition;
let currentAudio = null;

// -------------------------------
// SUBMIT TEXT
// -------------------------------
function submitText() {
    const text = document.getElementById("text-argument").value.trim();
    if (!text) {
        alert("Enter an argument or use voice input.");
        return;
    }
    sendArgument(text);
}

// -------------------------------
// SEND ARGUMENT
// -------------------------------
function sendArgument(argumentText) {
    const topic = document.getElementById("topic").value.trim();
    if (!topic) {
        alert("Please enter a debate topic.");
        return;
    }

    fetch("/debate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic, argument: argumentText })
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById("user-text").innerText = data.text;
        playAudio(data.audio_url);
    })
    .catch(() => alert("Server error"));
}

// -------------------------------
// VOICE INPUT
// -------------------------------
function startListening() {

    // 🔴 STOP AI AUDIO IMMEDIATELY
    if (currentAudio) {
        currentAudio.pause();
        currentAudio.currentTime = 0;
    }

    if (!('webkitSpeechRecognition' in window)) {
        alert("Use Chrome or Edge for voice input.");
        return;
    }

    recognition = new webkitSpeechRecognition();
    recognition.lang = "en-US";
    recognition.interimResults = false;

    document.getElementById("user-text").innerText = "Listening...";

    recognition.start();

    recognition.onresult = (event) => {
        const speech = event.results[0][0].transcript;
        document.getElementById("user-text").innerText = speech;
        sendArgument(speech);
    };

    recognition.onerror = () => {
        document.getElementById("user-text").innerText = "Could not hear you. Try again.";
    };
}

// -------------------------------
// PLAY AI AUDIO
// -------------------------------
function playAudio(url) {
    currentAudio = new Audio(url);
    currentAudio.play();
}

// -------------------------------
// END DEBATE & REVIEW
// -------------------------------
function getReview() {
    fetch("/review", { method: "POST" })
        .then(res => res.json())
        .then(data => {
            document.getElementById("user-text").innerText = data.text;
            playAudio(data.audio_url);
        });
}
