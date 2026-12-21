import logging

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

router = APIRouter()
logger = logging.getLogger(__name__)


class ChatRequest(BaseModel):
    user_input: str
    thread_id: str = "default"


class ChatResponse(BaseModel):
    route: str
    output: str
    summary: str = ""


@router.get("/health")
def health_check():
    return {"status": "healthy"}


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, http_request: Request):
    user_input = request.user_input.strip()
    if not user_input:
        raise HTTPException(status_code=422, detail="Prompt cannot be empty")

    thread_id = request.thread_id.strip() or "default"
    graph = http_request.app.state.graph
    try:
        result = await graph.ainvoke(
            {"user_input": user_input},
            config={"configurable": {"thread_id": thread_id}},
        )
    except Exception:
        logger.exception("Graph invocation failed")
        raise HTTPException(
            status_code=500,
            detail="The assistant could not process your request.",
        ) from None

    return {
        "route": result.get("route", "chat"),
        "output": result.get("output", ""),
        "summary": result.get("summary", ""),
    }


@router.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>LangGraph Agentic Assistant</title>
        <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/dompurify/dist/purify.min.js"></script>
        <style>
            :root {
                color-scheme: dark;
                --bg: #080d14;
                --panel: #101722;
                --panel-2: #151e2b;
                --border: #263448;
                --border-bright: #35506d;
                --text: #edf4ff;
                --muted: #91a1b7;
                --accent: #36d399;
                --accent-strong: #23b883;
                --danger: #ff7b72;
                --code: #0b1119;
                --user: #172a3d;
            }

            * {
                box-sizing: border-box;
            }

            body {
                min-height: 100vh;
                margin: 0;
                color: var(--text);
                font-family: Inter, Segoe UI, Arial, sans-serif;
                background:
                    radial-gradient(circle at 15% 15%, rgba(54, 211, 153, 0.08), transparent 28rem),
                    radial-gradient(circle at 85% 80%, rgba(66, 135, 245, 0.08), transparent 24rem),
                    linear-gradient(rgba(54, 211, 153, 0.025) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(54, 211, 153, 0.025) 1px, transparent 1px),
                    var(--bg);
                background-size: auto, auto, 32px 32px, 32px 32px, auto;
            }

            .app-shell {
                width: min(960px, calc(100% - 32px));
                height: calc(100vh - 48px);
                min-height: 620px;
                margin: 24px auto;
                display: grid;
                grid-template-rows: auto minmax(0, 1fr) auto;
                overflow: hidden;
                border: 1px solid var(--border);
                border-radius: 16px;
                background: rgba(16, 23, 34, 0.96);
                box-shadow: 0 24px 80px rgba(0, 0, 0, 0.42);
            }

            .app-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 16px;
                padding: 16px 20px;
                border-bottom: 1px solid var(--border);
                background: rgba(12, 18, 27, 0.72);
            }

            .brand {
                display: flex;
                align-items: center;
                gap: 12px;
            }

            .brand-mark {
                width: 38px;
                height: 38px;
                display: grid;
                place-items: center;
                border: 1px solid rgba(54, 211, 153, 0.45);
                border-radius: 10px;
                color: var(--accent);
                background: rgba(54, 211, 153, 0.08);
                font-size: 20px;
                box-shadow: inset 0 0 18px rgba(54, 211, 153, 0.06);
            }

            .brand h1 {
                margin: 0;
                font-size: 16px;
                letter-spacing: 0.01em;
            }

            .brand p {
                margin: 3px 0 0;
                color: var(--muted);
                font-size: 12px;
            }

            .system-status {
                display: flex;
                align-items: center;
                gap: 8px;
                color: var(--muted);
                font-size: 12px;
            }

            .status-dot {
                width: 8px;
                height: 8px;
                border-radius: 50%;
                background: var(--accent);
                box-shadow: 0 0 12px rgba(54, 211, 153, 0.8);
            }

            #chat {
                min-height: 0;
                overflow-y: auto;
                padding: 24px;
                scroll-behavior: smooth;
            }

            .message {
                max-width: 86%;
                margin-bottom: 16px;
                border: 1px solid var(--border);
                border-radius: 12px;
                background: var(--panel-2);
            }

            .message.user-message {
                margin-left: auto;
                border-color: var(--border-bright);
                background: var(--user);
            }

            .message.assistant-message {
                margin-right: auto;
            }

            .message-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 12px;
                padding: 10px 14px 0;
            }

            .message-author {
                color: var(--accent);
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 0.05em;
                text-transform: uppercase;
            }

            .user-message .message-author {
                color: #86bfff;
            }

            .message-content {
                padding: 8px 14px 14px;
            }

            .assistant {
                overflow-wrap: anywhere;
                line-height: 1.65;
            }

            .assistant p,
            .assistant ul,
            .assistant ol,
            .assistant table,
            .assistant blockquote,
            .assistant pre {
                margin: 0.6em 0;
            }

            .assistant pre {
                position: relative;
                overflow-x: auto;
                padding: 12px;
                border: 1px solid var(--border);
                border-radius: 8px;
                background: var(--code);
            }

            .assistant code {
                font-family: Consolas, "Courier New", monospace;
            }

            .assistant :not(pre) > code {
                padding: 2px 5px;
                border-radius: 4px;
                background: rgba(54, 211, 153, 0.09);
                color: #81e6bc;
            }

            .assistant table {
                display: block;
                overflow-x: auto;
                border-collapse: collapse;
            }

            .assistant th,
            .assistant td {
                border: 1px solid var(--border);
                padding: 6px 8px;
            }

            .assistant blockquote {
                border-left: 3px solid var(--accent);
                padding-left: 12px;
                color: var(--muted);
            }

            .copy-button {
                position: absolute;
                top: 6px;
                right: 6px;
                padding: 4px 8px;
                font-size: 12px;
                background: var(--panel);
                color: var(--text);
                border: 1px solid var(--border);
            }

            .copy-button:hover {
                background: var(--border);
            }

            .route {
                color: var(--muted);
                font-size: 11px;
                white-space: nowrap;
            }

            details {
                margin: 0 14px 12px;
                padding: 10px;
                border: 1px solid var(--border);
                border-radius: 8px;
            }

            details summary {
                cursor: pointer;
                color: var(--accent);
                font-size: 12px;
            }

            .welcome {
                max-width: 620px;
                margin: 38px auto 20px;
                text-align: center;
            }

            .welcome-icon {
                width: 64px;
                height: 64px;
                display: grid;
                place-items: center;
                margin: 0 auto 18px;
                border: 1px solid rgba(54, 211, 153, 0.38);
                border-radius: 18px;
                color: var(--accent);
                background: rgba(54, 211, 153, 0.08);
                font-size: 28px;
            }

            .welcome h2 {
                margin: 0 0 8px;
                font-size: 22px;
            }

            .welcome p {
                margin: 0 0 18px;
                color: var(--muted);
            }

            .suggestions {
                display: grid;
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 10px;
            }

            .suggestion {
                min-height: 64px;
                padding: 12px;
                text-align: left;
                color: var(--text);
                border: 1px solid var(--border);
                background: var(--panel-2);
            }

            .suggestion:hover {
                border-color: var(--accent);
                background: rgba(54, 211, 153, 0.07);
            }

            #input-area {
                display: flex;
                align-items: flex-end;
                gap: 10px;
            }

            #prompt {
                flex: 1;
                min-width: 0;
                padding: 13px 14px;
                font-size: 16px;
                color: var(--text);
                border-radius: 10px;
                border: 1px solid var(--border);
                background: var(--panel-2);
                outline: none;
            }

            #prompt::placeholder {
                color: #6f8097;
            }

            #prompt:focus {
                border-color: var(--accent);
                box-shadow: 0 0 0 3px rgba(54, 211, 153, 0.09);
            }

            button {
                font-family: inherit;
                cursor: pointer;
                border: none;
                border-radius: 10px;
            }

            #sendButton {
                min-width: 94px;
                height: 48px;
                padding: 12px 18px;
                color: #04110d;
                background: var(--accent);
                font-weight: 800;
            }

            #sendButton:hover:not(:disabled) {
                background: #56dfab;
            }

            button:disabled {
                opacity: 0.55;
                cursor: not-allowed;
            }

            .composer {
                padding: 14px 20px 12px;
                border-top: 1px solid var(--border);
                background: rgba(12, 18, 27, 0.92);
            }

            #status {
                min-height: 18px;
                margin-top: 8px;
                color: var(--muted);
                font-size: 14px;
            }

            :focus-visible {
                outline: 3px solid rgba(54, 211, 153, 0.55);
                outline-offset: 2px;
            }

            @media (max-width: 680px) {
                .app-shell {
                    width: 100%;
                    height: 100vh;
                    min-height: 0;
                    margin: 0;
                    border: none;
                    border-radius: 0;
                }

                .app-header {
                    padding: 12px 14px;
                }

                .brand p,
                .system-status span {
                    display: none;
                }

                #chat {
                    padding: 14px;
                }

                .message {
                    max-width: 94%;
                }

                .suggestions {
                    grid-template-columns: 1fr;
                }

                .composer {
                    padding: 10px 12px;
                }

                #sendButton {
                    min-width: 72px;
                    padding-inline: 12px;
                }
            }
        </style>
    </head>
    <body>
    <main class="app-shell">
        <header class="app-header">
            <div class="brand">
                <div class="brand-mark" aria-hidden="true">&#9672;</div>
                <div>
                    <h1>Cyber Defense Assistant</h1>
                    <p>LangGraph orchestration with GPT-5.4-mini by Deepak Velusamy</p>
                </div>
            </div>
            <div class="system-status" title="API ready">
                <span class="status-dot" aria-hidden="true"></span>
                <span>System ready</span>
            </div>
        </header>

        <div id="chat" role="log" aria-live="polite" aria-relevant="additions">
            <section class="welcome" id="welcome">
                <div class="welcome-icon" aria-hidden="true">&#9638;</div>
                <h2>How can I help investigate?</h2>
                <p>Generate detection queries, analyze security concepts, or inspect Cribl resources.</p>
                <div class="suggestions" aria-label="Example prompts">
                    <button class="suggestion" type="button" data-prompt="Write a KQL query to detect suspicious PowerShell downloads">
                        Detect suspicious PowerShell activity
                    </button>
                    <button class="suggestion" type="button" data-prompt="Explain common KQL operators for threat hunting">
                        Explore threat hunting KQL
                    </button>
                    <button class="suggestion" type="button" data-prompt="Show Cribl routes and their configured destinations">
                        Inspect Cribl routes
                    </button>
                    <button class="suggestion" type="button" data-prompt="Create a Sigma rule for encoded PowerShell commands">
                        Create a Sigma detection
                    </button>
                </div>
            </section>
        </div>

        <div class="composer">
            <form id="chat-form">
                <div id="input-area">
                    <label for="prompt" class="route">Prompt</label>
                    <input
                        id="prompt"
                        name="prompt"
                        type="text"
                        placeholder="Ask about threats, KQL, Sigma, or Cribl..."
                        autocomplete="off"
                        aria-describedby="status"
                    >
                    <button id="sendButton" type="submit">Send</button>
                </div>
            </form>
            <div id="status" role="status" aria-live="polite"></div>
        </div>
    </main>
    <script>
        let sending = false;
        let threadId = sessionStorage.getItem("langgraph-thread-id");
        if (!threadId) {
            threadId = crypto.randomUUID();
            sessionStorage.setItem("langgraph-thread-id", threadId);
        }
        let activeRequest = null;

        if (window.marked) {
            marked.setOptions({
                breaks: true,
                gfm: true,
            });
        }

        function renderMarkdown(container, text) {
            if (typeof text !== "string" || !text.trim()) {
                container.textContent = "";
                return;
            }

            if (!window.marked || !window.DOMPurify) {
                container.textContent = text;
                return;
            }

            const rawHtml = marked.parse(text);
            container.innerHTML = DOMPurify.sanitize(rawHtml);

            container.querySelectorAll("pre").forEach(function (pre) {
                const copyButton = document.createElement("button");
                copyButton.type = "button";
                copyButton.className = "copy-button";
                copyButton.textContent = "Copy";
                copyButton.setAttribute("aria-label", "Copy code");
                copyButton.addEventListener("click", async function () {
                    const code = pre.querySelector("code");
                    try {
                        await navigator.clipboard.writeText(code ? code.textContent : pre.textContent);
                        copyButton.textContent = "Copied";
                        setTimeout(function () {
                            copyButton.textContent = "Copy";
                        }, 1500);
                    } catch (error) {
                        copyButton.textContent = "Copy failed";
                    }
                });
                pre.appendChild(copyButton);
            });
        }

        async function sendMessage() {
            if (sending) {
                return;
            }

            const promptInput = document.getElementById("prompt");
            const sendButton = document.getElementById("sendButton");
            const chat = document.getElementById("chat");
            const status = document.getElementById("status");

            const prompt = promptInput.value.trim();
            if (!prompt) {
                status.textContent = "Enter a prompt.";
                promptInput.focus();
                return;
            }

            sending = true;
            sendButton.disabled = true;

            const welcome = document.getElementById("welcome");
            if (welcome) {
                welcome.remove();
            }

            const userMessage = document.createElement("div");
            userMessage.className = "message user-message";

            const userHeader = document.createElement("div");
            userHeader.className = "message-header";

            const userLabel = document.createElement("div");
            userLabel.className = "message-author";
            userLabel.textContent = "Analyst";

            userHeader.appendChild(userLabel);

            const userText = document.createElement("div");
            userText.className = "message-content";
            userText.textContent = prompt;

            userMessage.appendChild(userHeader);
            userMessage.appendChild(userText);
            chat.appendChild(userMessage);

            promptInput.value = "";
            status.textContent = "LLM is thinking...";
            chat.scrollTop = chat.scrollHeight;

            const assistantMessage = document.createElement("div");
            assistantMessage.className = "message assistant-message";

            const assistantHeader = document.createElement("div");
            assistantHeader.className = "message-header";

            const assistantLabel = document.createElement("div");
            assistantLabel.className = "message-author";
            assistantLabel.textContent = "Assistant";

            const assistantText = document.createElement("div");
            assistantText.className = "assistant message-content";

            const routeText = document.createElement("div");
            routeText.className = "route";
            routeText.textContent = "Analyzing";

            assistantHeader.appendChild(assistantLabel);
            assistantHeader.appendChild(routeText);
            assistantMessage.appendChild(assistantHeader);
            assistantMessage.appendChild(assistantText);
            chat.appendChild(assistantMessage);

            activeRequest = new AbortController();

            try {
                const response = await fetch("/chat", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ user_input: prompt, thread_id: threadId }),
                    signal: activeRequest.signal,
                });

                const data = await response.json().catch(function () {
                    return null;
                });

                if (!response.ok) {
                    const detail = data && data.detail ? data.detail : "Server returned HTTP " + response.status;
                    throw new Error(detail);
                }

                renderMarkdown(assistantText, data.output || "");
                routeText.textContent = "Route: " + data.route;
            } catch (error) {
                assistantText.textContent =
                    error.name === "AbortError"
                        ? "Request canceled."
                        : "Error communicating with API: " + error.message;
                routeText.textContent = "";
            } finally {
                sending = false;
                activeRequest = null;
                sendButton.disabled = false;
                promptInput.focus();
                status.textContent = "";
                chat.scrollTop = chat.scrollHeight;
            }
        }

        document.getElementById("chat-form").addEventListener("submit", function (event) {
            event.preventDefault();
            sendMessage();
        });

        document.querySelectorAll(".suggestion").forEach(function (button) {
            button.addEventListener("click", function () {
                const promptInput = document.getElementById("prompt");
                promptInput.value = button.dataset.prompt;
                promptInput.focus();
                sendMessage();
            });
        });
    </script>
    </body>
    </html>
    """
