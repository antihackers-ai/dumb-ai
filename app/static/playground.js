const chatLog = document.getElementById("chat-log");
const composer = document.getElementById("composer");
const messageInput = document.getElementById("message");
const sendButton = document.getElementById("send");
const usageLine = document.getElementById("usage-line");
const conversationLabel = document.getElementById("conversation-id");
const emptyState = document.getElementById("chat-empty");
const modelSelect = document.getElementById("model");
const modelHint = document.getElementById("model-hint");
let conversationId = null;
const totals = { prompt: 0, completion: 0, cost: 0 };

document.querySelectorAll("input[type=range][data-output]").forEach((slider) => {
  const output = slider.closest(".setting").querySelector("output");
  const format = () => (output.textContent = slider.dataset.output === "integer" ? slider.value : Number(slider.value).toFixed(2));
  slider.addEventListener("input", format);
  format();
});

modelSelect.addEventListener("change", () => {
  modelHint.textContent = window.DUMBAI_MODEL_HINTS[modelSelect.value];
});

function addBlock(role, text, extraClass = "") {
  emptyState.hidden = true;
  const block = document.createElement("div");
  block.className = `message-block ${role} ${extraClass}`;
  const label = document.createElement("span");
  label.className = "message-role";
  label.textContent = role === "tool" ? "Tool" : role;
  const body = document.createElement("div");
  body.className = "message-text";
  body.textContent = text;
  block.append(label, body);
  chatLog.append(block);
  chatLog.scrollTop = chatLog.scrollHeight;
  return block;
}

function addMeta(block, parts) {
  const meta = document.createElement("div");
  meta.className = "message-meta";
  parts.forEach((part) => {
    const item = document.createElement("span");
    item.textContent = part;
    meta.append(item);
  });
  block.append(meta);
}

function renderTotals() {
  usageLine.replaceChildren(
    ...[`Prompt ${totals.prompt}`, `Completion ${totals.completion}`, `Total ${totals.prompt + totals.completion} tokens`, `$${totals.cost.toFixed(6)}`].map((text) => {
      const item = document.createElement("span");
      item.textContent = text;
      return item;
    }),
  );
}

async function send(text) {
  if (!text.trim()) return;
  addBlock("user", text);
  messageInput.value = "";
  sendButton.disabled = true;
  const pending = addBlock("assistant", "Generating", "pending");
  const tools = document.getElementById("tool-fetch").checked ? ["fetch_url"] : [];
  const started = performance.now();
  try {
    const response = await fetch("/v1/chat", {
      method: "POST",
      headers: { "Authorization": `Bearer ${window.DUMBAI_PLAYGROUND_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        model: modelSelect.value,
        system: document.getElementById("system").value,
        message: text,
        conversation_id: conversationId,
        tools,
      }),
    });
    const answer = await response.json();
    pending.remove();
    if (!response.ok) {
      addBlock("assistant", answer.detail || "Something went wrong.", "error");
      return;
    }
    for (const toolCall of answer.tool_calls) {
      const outcome = toolCall.error ? `refused: ${toolCall.error}` : `HTTP ${toolCall.status}`;
      addBlock("tool", `fetch_url("${toolCall.arguments.url}")  ${outcome}`);
    }
    const block = addBlock("assistant", answer.message.content);
    const elapsed = Math.round(performance.now() - started);
    addMeta(block, [answer.model, `${answer.usage.prompt_tokens} in`, `${answer.usage.completion_tokens} out`, `$${answer.usage.cost_usd.toFixed(6)}`, `${elapsed} ms`]);
    totals.prompt += answer.usage.prompt_tokens;
    totals.completion += answer.usage.completion_tokens;
    totals.cost += answer.usage.cost_usd;
    renderTotals();
    conversationId = answer.conversation_id;
    conversationLabel.textContent = conversationId;
  } catch (error) {
    pending.remove();
    addBlock("assistant", "Network error. Is the server running?", "error");
  } finally {
    sendButton.disabled = false;
  }
}

composer.addEventListener("submit", (event) => {
  event.preventDefault();
  send(messageInput.value);
});
messageInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && (event.metaKey || event.ctrlKey || !event.shiftKey)) {
    event.preventDefault();
    send(messageInput.value);
  }
});
document.querySelectorAll(".suggestion").forEach((button) => button.addEventListener("click", () => send(button.textContent)));
document.getElementById("reset").addEventListener("click", () => {
  conversationId = null;
  conversationLabel.textContent = "New conversation";
  chatLog.querySelectorAll(".message-block").forEach((block) => block.remove());
  emptyState.hidden = false;
  Object.assign(totals, { prompt: 0, completion: 0, cost: 0 });
  renderTotals();
});

const initialPrompt = new URLSearchParams(location.search).get("prompt");
if (initialPrompt) send(initialPrompt);

const wideLayout = window.matchMedia("(min-width: 1025px)");
function syncPanels() {
  document.querySelectorAll(".console-panel").forEach((panel) => {
    if (wideLayout.matches) panel.open = true;
  });
}
if (!wideLayout.matches) document.querySelector(".console-settings").open = false;
wideLayout.addEventListener("change", syncPanels);
document.querySelectorAll(".console-panel > summary").forEach((summary) => {
  summary.addEventListener("click", (event) => {
    if (wideLayout.matches) event.preventDefault();
  });
});
