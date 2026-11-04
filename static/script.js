
const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const chatMessages = document.getElementById("chatMessages");
const sendButton = document.getElementById("sendButton");

let isSending = false;


// Add a message to the chat window
function addMessage(message, sender) {
    const row = document.createElement("div");
    row.classList.add("message-row");

    const content = document.createElement("div");
    content.classList.add("message-content");

    const bubble = document.createElement("div");
    bubble.classList.add("message", sender);

    // Display text safely
    bubble.textContent = message;

    if (sender === "bot-message") {
        row.classList.add("bot-row");

        const avatar = document.createElement("div");
        avatar.classList.add("small-avatar");
        avatar.textContent = "✦";

        const label = document.createElement("span");
        label.classList.add("message-sender");
        label.textContent = "InterviewAI";

        content.appendChild(label);
        content.appendChild(bubble);

        row.appendChild(avatar);
        row.appendChild(content);
    } else {
        row.classList.add("user-row");

        content.appendChild(bubble);
        row.appendChild(content);
    }

    chatMessages.appendChild(row);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Show the typing animation
function showTyping() {
    const row = document.createElement("div");
    row.classList.add("message-row", "bot-row");

    const avatar = document.createElement("div");
    avatar.classList.add("small-avatar");
    avatar.textContent = "✦";

    const content = document.createElement("div");
    content.classList.add("message-content");

    const label = document.createElement("span");
    label.classList.add("message-sender");
    label.textContent = "InterviewAI is typing...";

    const bubble = document.createElement("div");
    bubble.classList.add("message", "bot-message", "typing-indicator");

    for (let i = 0; i < 3; i++) {
        const dot = document.createElement("span");
        bubble.appendChild(dot);
    }

    content.appendChild(label);
    content.appendChild(bubble);

    row.appendChild(avatar);
    row.appendChild(content);

    chatMessages.appendChild(row);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return row;
}


// Send a message to Flask and receive the AI response
async function sendMessage(message) {
    if (!message || isSending) {
        return;
    }

    isSending = true;
    userInput.disabled = true;
    sendButton.disabled = true;

    addMessage(message, "user-message");

    const typingRow = showTyping();

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        });

        const data = await response.json();

        typingRow.remove();

        if (!response.ok) {
            addMessage(
                data.reply || data.error ||
                "Sorry, something went wrong. Please try again.",
                "bot-message"
            );
        } else {
            addMessage(
                data.reply ||
                "I couldn't generate a response. Please try again.",
                "bot-message"
            );
        }

    } catch (error) {
        typingRow.remove();

        addMessage(
            "I couldn't connect to the server. Please check that Flask is running and try again.",
            "bot-message"
        );

        console.error("Chat error:", error);

    } finally {
        isSending = false;
        userInput.disabled = false;
        sendButton.disabled = false;
        userInput.focus();
    }
}


// Handle the Send button and Enter key
chatForm.addEventListener("submit", function(event) {
    event.preventDefault();

    const message = userInput.value.trim();

    if (!message || isSending) {
        return;
    }

    userInput.value = "";
    sendMessage(message);
});


// Handle the suggested prompt buttons
document.querySelectorAll(".prompt-chip").forEach(function(button) {
    button.addEventListener("click", function() {
        const message = button.dataset.message;

        if (message && !isSending) {
            sendMessage(message);
        }
    });
});
