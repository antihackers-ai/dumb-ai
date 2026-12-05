const chatLog = document.getElementById("chat-log");
const composer = document.getElementById("composer");
const messageInput = document.getElementById("message");
const sendButton = document.getElementById("send");
const usageLine = document.getElementById("usage-line");
const conversationLabel = document.getElementById("conversation-id");
const temperatureInput = document.getElementById("temperature");
const emptyState = document.getElementById("chat-empty");
let conversationId = null;

temperatureInput.addEventListener("input", () => {
  document.getElementById("temperature-value").textContent = temperatureInput.value;
});

function addBubble(role, text, extraClass = "") {
  emptyState.hidden = true;
  const row = document.createElement("div");
  row.className = `chat-row ${role} ${extraClass}`;
  const label = document.createElement("span");
  label.className = "chat-role";
  label.textContent = role === "user" ? "You" : role === "tool" ? "Tool call" : "dumb-1";
  const bubble = document.createElement("div");
  bubble.className = "chat-bubble";
  bubble.textContent = text;
  row.append(label, bubble);
  chatLog.append(row);
  chatLog.scrollTop = chatLog.scrollHeight;
  return row;
}

async function send(text) {
  if (!text.trim()) return;
  addBubble("user", text);
  messageInput.value = "";
  sendButton.disabled = true;
  const pending = addBubble("assistant", "Thinking", "pending");
  const tools = document.getElementById("tool-fetch").checked ? ["fetch_url"] : [];
  try {
    const response = await fetch("/v1/chat", {
      method: "POST",
      headers: { "Authorization": `Bearer ${window.DUMBAI_PLAYGROUND_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        model: document.getElementById("model").value,
        system: document.getElementById("system").value,
        message: text,
        conversation_id: conversationId,
        tools,
      }),
    });
    const answer = await response.json();
    pending.remove();
    if (!response.ok) {
      addBubble("assistant", answer.detail || "Something went wrong.", "error");
      return;
    }
    for (const toolCall of answer.tool_calls) {
      const outcome = toolCall.error ? `refused: ${toolCall.error}` : `HTTP ${toolCall.status}`;
      addBubble("tool", `fetch_url("${toolCall.arguments.url}")  ${outcome}`);
    }
    const row = addBubble("assistant", answer.message.content);
    row.querySelector(".chat-role").textContent = answer.model;
    conversationId = answer.conversation_id;
    conversationLabel.textContent = conversationId;
    usageLine.textContent = `${answer.usage.total_tokens} tokens · $${answer.usage.cost_usd.toFixed(6)} · key total $${answer.usage.key_total_cost_usd.toFixed(4)}`;
  } catch (error) {
    pending.remove();
    addBubble("assistant", "Network error. Is the server running?", "error");
  } finally {
    sendButton.disabled = false;
  }
}

composer.addEventListener("submit", (event) => {
  event.preventDefault();
  send(messageInput.value);
});
messageInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    send(messageInput.value);
  }
});
document.querySelectorAll(".suggestion").forEach((button) => button.addEventListener("click", () => send(button.textContent)));
document.getElementById("reset").addEventListener("click", () => {
  conversationId = null;
  conversationLabel.textContent = "New";
  chatLog.querySelectorAll(".chat-row").forEach((row) => row.remove());
  emptyState.hidden = false;
});
