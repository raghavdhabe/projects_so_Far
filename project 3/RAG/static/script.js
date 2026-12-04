const chatBox = document.getElementById("chat-box");
const input = document.getElementById("user-input");
const fileInput = document.getElementById("file-input");

function addMessage(text, type) {
    const div = document.createElement("div");
    div.classList.add("message", type);
    div.innerText = text;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {
    const msg = input.value;
    if (!msg) return;

    addMessage(msg, "user");
    input.value = "";

    const res = await fetch("/chat", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({message: msg})
    });

    if (!res.ok) {
        addMessage("Server error", "bot");
        return;
    }

    const data = await res.json();
    addMessage(data.reply, "bot");
}

// upload PDF
fileInput.addEventListener("change", async () => {
    const file = fileInput.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("pdf", file);

    addMessage("Uploading PDF...", "bot");

    try {
        const res = await fetch("/upload", { // flask is listening in on that domain + port, to see if http request of THAT type is coming. 
            method: "POST",
            body: formData
        });

        const data = await res.json();

        if (!res.ok) {
            addMessage(`❌ Upload failed: ${data.error}`, "bot");
            return;
        }

        addMessage(`✅ Uploaded successfully: ${data.filename}`, "bot");

    } catch (err) {
        addMessage("❌ Upload error (server not reachable)", "bot");
    }
});