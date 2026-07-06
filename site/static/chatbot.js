/* HistOracle — chatbot widget
 *
 * Inserts a floating chat bubble + panel into any page.
 * Reads the current character context from <body data-character="...">.
 * Talks to the FastAPI backend at the path in window.HISTORACLE_API_BASE
 * (defaults to same-origin "/api/chat").
 */

(function () {
  const API_BASE = window.HISTORACLE_API_BASE || "";
  const CHARACTER = document.body.getAttribute("data-character") || null;

  // Suggested first prompts. Per-character if we know who.
  const SUGGEST_DEFAULT = [
    "Why these 7 figures?",
    "What is HistOracle?",
    "Why did Cleopatra get cut?",
    "Why is Marie Curie ranked first?"
  ];
  const SUGGEST_PER = {
    "marie-curie": [
      "What did the lab smell like the night you saw the glow?",
      "What did you eat as a poor student in Paris?",
      "Why polonium?"
    ],
    "einstein": [
      "Why didn't you wear socks?",
      "Tell me about the day you died.",
      "Why did you turn down Israel?"
    ],
    "davinci": [
      "Why do you write backwards?",
      "Why did you never finish the Mona Lisa?",
      "What does your studio smell like?"
    ],
    "shakespeare": [
      "Did you really write all the plays?",
      "Translate one of your dirtiest puns.",
      "What did the Globe smell like in July?"
    ],
    "armstrong": [
      "What did the moon actually smell like?",
      "What were you thinking before you stepped off the ladder?",
      "Tell me about the 21-day quarantine."
    ],
    "tesla": [
      "Tell me about the white pigeon.",
      "Did Edison really steal from you?",
      "Why threes?"
    ],
    "michelangelo": [
      "You really never tasted a tomato?",
      "Why were you and Pope Julius II constantly fighting?",
      "Read me a sonnet to Tommaso."
    ]
  };

  // Mount markup ----------------------------------------------------------
  const toggle = document.createElement("button");
  toggle.className = "ho-chat-toggle";
  toggle.setAttribute("aria-label", "Open HistOracle chat");
  toggle.innerHTML = `
    <svg class="ho-icon-chat" viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 5.92 2 10.7c0 2.4 1.13 4.56 2.94 6.13L4 22l5.4-2.5c.85.16 1.7.24 2.6.24 5.52 0 10-3.92 10-8.7S17.52 2 12 2z"/></svg>
    <svg class="ho-icon-close" viewBox="0 0 24 24"><path d="M18.3 5.71L12 12l6.3 6.3-1.4 1.4L10.6 13.4l-6.3 6.3-1.4-1.4L9.2 12 2.9 5.71l1.4-1.4L10.6 10.6l6.3-6.3z"/></svg>
  `;

  const panel = document.createElement("aside");
  panel.className = "ho-chat-panel";
  panel.innerHTML = `
    <div class="ho-chat-head">
      <span class="ho-dot"></span>
      <div class="ho-titlewrap">
        <div class="ho-title">HistOracle Assistant</div>
        <div class="ho-sub">Powered by NVIDIA Nemotron · grounded in our research</div>
      </div>
    </div>
    <div class="ho-chat-body" id="ho-body"></div>
    <div class="ho-suggest" id="ho-suggest"></div>
    <div class="ho-chat-input">
      <textarea id="ho-input" rows="1" placeholder="Ask about the lineup, the methodology, or a figure..."></textarea>
      <button id="ho-send" aria-label="Send">
        <svg viewBox="0 0 24 24"><path d="M3 11.5L21 3l-8.5 18-2-8z"/></svg>
      </button>
    </div>
    <div class="ho-chat-foot">
      Answers grounded in HistOracle research. <strong>Verify before citing.</strong>
    </div>
  `;

  document.body.appendChild(toggle);
  document.body.appendChild(panel);

  const body    = panel.querySelector("#ho-body");
  const input   = panel.querySelector("#ho-input");
  const sendBtn = panel.querySelector("#ho-send");
  const sugBox  = panel.querySelector("#ho-suggest");

  // State -----------------------------------------------------------------
  const history = []; // [{role, content}]
  let isPending = false;

  // Helpers ---------------------------------------------------------------
  function appendMessage(role, text, opts = {}) {
    const div = document.createElement("div");
    div.className = "ho-msg " + role;
    if (opts.error) div.classList.add("error");
    // Lightweight markdown: bold **x**, italic *x*
    const html = String(text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/(^|[\s(])\*([^\s*][^*]*?)\*/g, "$1<em>$2</em>");
    div.innerHTML = html;
    body.appendChild(div);
    body.scrollTop = body.scrollHeight;
    return div;
  }

  function showTyping() {
    const t = document.createElement("div");
    t.className = "ho-typing";
    t.innerHTML = "<span></span><span></span><span></span>";
    body.appendChild(t);
    body.scrollTop = body.scrollHeight;
    return t;
  }

  function renderSuggest() {
    sugBox.innerHTML = "";
    const list = (CHARACTER && SUGGEST_PER[CHARACTER]) || SUGGEST_DEFAULT;
    list.forEach(text => {
      const b = document.createElement("button");
      b.textContent = text;
      b.onclick = () => { input.value = text; input.focus(); send(); };
      sugBox.appendChild(b);
    });
  }

  function autosize() {
    input.style.height = "auto";
    input.style.height = Math.min(110, input.scrollHeight) + "px";
  }

  async function send() {
    const text = input.value.trim();
    if (!text || isPending) return;
    isPending = true; sendBtn.disabled = true;

    appendMessage("user", text);
    history.push({ role: "user", content: text });
    input.value = "";
    autosize();
    sugBox.innerHTML = ""; // clear suggestions after first send

    const typing = showTyping();

    try {
      const res = await fetch(API_BASE + "/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          messages: history,
          character: CHARACTER,
        }),
      });
      typing.remove();
      if (!res.ok) {
        const errBody = await res.text();
        appendMessage("bot", `The assistant is unavailable right now (HTTP ${res.status}). ${errBody.slice(0,200)}`, { error: true });
      } else {
        const data = await res.json();
        const reply = data.reply || "(empty response)";
        appendMessage("bot", reply);
        history.push({ role: "assistant", content: reply });
      }
    } catch (err) {
      typing.remove();
      appendMessage("bot", "Network error reaching the assistant. Is the server running?", { error: true });
    } finally {
      isPending = false; sendBtn.disabled = false;
      input.focus();
    }
  }

  // Wire up ---------------------------------------------------------------
  toggle.addEventListener("click", () => {
    const open = panel.classList.toggle("open");
    toggle.classList.toggle("open", open);
    if (open) {
      input.focus();
      if (!history.length) {
        const charLabel = CHARACTER
          ? CHARACTER.replace("-", " ").replace(/\b\w/g, c => c.toUpperCase())
          : null;
        const greet = charLabel
          ? `Hello. I can answer anything about HistOracle, the launch lineup, or **${charLabel}** specifically. Pick a prompt below or ask your own question.`
          : "Hello. I can answer anything about HistOracle, the seven launch figures, the research methodology, or the predictive engagement model. Pick a prompt below or ask your own question.";
        appendMessage("bot", greet);
      }
    }
  });

  sendBtn.addEventListener("click", send);
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  });
  input.addEventListener("input", autosize);

  renderSuggest();
})();
