const API_BASE = "";

const fileInput = document.getElementById("fileInput");
const uploadZone = document.getElementById("uploadZone");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");
const documentsList = document.getElementById("documentsList");
const currentDocLabel = document.getElementById("currentDocLabel");
const chatScroll = document.getElementById("chatScroll");
const emptyState = document.getElementById("emptyState");
const chatInput = document.getElementById("chatInput");
const sendBtn = document.getElementById("sendBtn");
const answerText = document.getElementById("answerText");
const sourcesContent = document.getElementById("sourcesContent");
const clearChatBtn = document.getElementById("clearChatBtn");

let selectedFile = null;
let chatHistory = [];

uploadZone.addEventListener("click", () => fileInput.click());

fileInput.addEventListener("change", (e) => {
  selectedFile = e.target.files[0] || null;
  uploadStatus.textContent = selectedFile
    ? `Selected: ${selectedFile.name}`
    : "";
});

uploadBtn.addEventListener("click", uploadDocument);
sendBtn.addEventListener("click", sendMessage);
clearChatBtn.addEventListener("click", clearChat);

chatInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

async function uploadDocument() {
  if (!selectedFile) {
    uploadStatus.textContent = "Please choose a PDF first.";
    return;
  }

  const formData = new FormData();
  formData.append("file", selectedFile);

  uploadStatus.textContent = "Uploading and indexing...";

  try {
    const res = await fetch(`${API_BASE}/documents/upload`, {
      method: "POST",
      body: formData,
    });

    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.detail || "Upload failed.");
    }

    uploadStatus.textContent = `Uploaded: ${data.filename} | Pages: ${data.pages} | Chunks: ${data.chunks_created}`;
    currentDocLabel.textContent = `${data.filename} · ${data.pages} pages · ${data.chunks_created} chunks`;

    await loadDocuments();
  } catch (err) {
    uploadStatus.textContent = `Upload failed: ${err.message}`;
  }
}

async function loadDocuments() {
  try {
    const res = await fetch(`${API_BASE}/documents`);
    const data = await res.json();

    documentsList.innerHTML = "";

    for (const doc of data.documents) {
      const card = document.createElement("div");
      card.className = "doc-card";

      const name = document.createElement("div");
      name.className = "doc-name";
      name.textContent = doc.filename;

      const deleteBtn = document.createElement("button");
      deleteBtn.className = "doc-delete";
      deleteBtn.type = "button";
      deleteBtn.dataset.filename = doc.filename;
      deleteBtn.title = `Delete ${doc.filename}`;
      deleteBtn.setAttribute("aria-label", `Delete ${doc.filename}`);
      deleteBtn.textContent = "🗑";

      card.append(name, deleteBtn);
      documentsList.appendChild(card);
    }
  } catch (err) {
    documentsList.innerHTML = `<div class="backend-text">Could not load documents.</div>`;
  }
}

documentsList.addEventListener("click", async (e) => {
  const deleteBtn = e.target.closest(".doc-delete");
  if (!deleteBtn) return;

  const filename = deleteBtn.dataset.filename;
  if (!confirm(`Delete "${filename}"?`)) return;

  deleteBtn.disabled = true;
  deleteBtn.textContent = "...";

  try {
    const res = await fetch(`${API_BASE}/documents/${encodeURIComponent(filename)}`, {
      method: "DELETE",
    });
    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.detail || "Delete failed.");
    }

    uploadStatus.textContent = `Deleted: ${data.filename}`;
    if (currentDocLabel.textContent.includes(data.filename)) {
      currentDocLabel.textContent = "No document uploaded yet";
    }
    await loadDocuments();
  } catch (err) {
    uploadStatus.textContent = `Delete failed: ${err.message}`;
    deleteBtn.disabled = false;
    deleteBtn.textContent = "🗑";
  }
});

async function sendMessage() {
  const question = chatInput.value.trim();
  if (!question) return;

  if (emptyState) emptyState.remove();

  addMessage("user", question);
  chatInput.value = "";

  addMessage("ai", "Thinking...", true);

  try {
    const res = await fetch(`${API_BASE}/chat/ask`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        question,
        chat_history: chatHistory,
      }),
    });

    const data = await res.json();

    removeThinking();

    if (!res.ok) {
      throw new Error(data.detail || "Question failed.");
    }

    addMessage("ai", data.answer);

    chatHistory.push({
      question,
      answer: data.answer,
    });

    answerText.textContent = data.answer;
    renderSources(data.citations || []);
  } catch (err) {
    removeThinking();
    addMessage("ai", `Error: ${err.message}`);
  }
}

function addMessage(role, text, thinking = false) {
  const message = document.createElement("div");
  message.className = `message ${role}`;
  if (thinking) message.id = "thinkingMessage";

  message.innerHTML = `
    <div class="msg-avatar ${role === "ai" ? "ai" : ""}">
      ${role === "ai" ? "⬡" : "◎"}
    </div>
    <div class="msg-body">
      <div class="msg-role">${role === "ai" ? "ASSISTANT" : "YOU"}</div>
      <div class="msg-bubble ${role === "ai" ? "ai" : "user-b"}">${text}</div>
    </div>
  `;

  chatScroll.appendChild(message);
  chatScroll.scrollTop = chatScroll.scrollHeight;
}

function removeThinking() {
  const thinking = document.getElementById("thinkingMessage");
  if (thinking) thinking.remove();
}

function renderSources(citations) {
  if (!citations.length) {
    sourcesContent.textContent = "No citations returned.";
    return;
  }

  const seen = new Set();
  const unique = [];

  for (const c of citations) {
    const key = `${c.source}|${c.page}`;
    if (!seen.has(key)) {
      seen.add(key);
      unique.push(c);
    }
  }

  sourcesContent.innerHTML = unique
    .map((c) => `<div>• ${c.source} — Page ${c.page}</div>`)
    .join("");
}

function clearChat() {
  chatHistory = [];
  chatScroll.innerHTML = `
    <div class="empty-state" id="emptyState">
      <div class="empty-glow">🔍</div>
      <div class="empty-title">Ask anything about your document</div>
      <div class="empty-desc">
        Upload a PDF, then ask grounded questions with real citations.
      </div>
    </div>
  `;
  answerText.textContent = "No answer yet.";
  sourcesContent.textContent = "No citations yet.";
}

loadDocuments();
