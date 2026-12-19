(() => {
  const form = document.getElementById("chat-form");
  const input = document.getElementById("chat-input");
  const sendButton = document.getElementById("chat-send");
  const messagesNode = document.getElementById("chat-messages");
  const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content || "";
  const conversation = [];

  function addMessage(role, text, extraClass = "") {
    const node = document.createElement("div");
    node.className = `chat-message ${role} ${extraClass}`.trim();
    node.textContent = text;
    messagesNode.appendChild(node);
    messagesNode.scrollTop = messagesNode.scrollHeight;
    return node;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = input.value.trim();
    if (!message || sendButton.disabled) return;

    conversation.push({ role: "user", content: message });
    addMessage("user", message);
    input.value = "";
    sendButton.disabled = true;
    sendButton.textContent = "Thinking...";
    const pending = addMessage("assistant", "Thinking...");
    const prompt = conversation.slice(-10)
      .map((item) => `${item.role === "user" ? "Student" : "Assistant"}: ${item.content}`)
      .join("\n\n");

    try {
      const response = await fetch("/api/assistant/chat", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken },
        body: JSON.stringify({ prompt })
      });
      const data = await response.json();
      pending.remove();
      if (!response.ok) {
        addMessage("assistant", data.error || "Something went wrong. Please try again.", "error");
        conversation.pop();
        return;
      }
      const reply = data.reply || "I couldn't generate a response.";
      conversation.push({ role: "assistant", content: reply });
      addMessage("assistant", reply);
    } catch (error) {
      pending.remove();
      addMessage("assistant", "Could not reach the assistant. Check your connection and try again.", "error");
      conversation.pop();
    } finally {
      sendButton.disabled = false;
      sendButton.textContent = "Send";
      input.focus();
    }
  });
})();
