const form = document.getElementById("form");
const input = document.getElementById("question");
const chat = document.getElementById("chat");
const send = document.getElementById("send");
const agent = document.getElementById("agent");
const llm = document.getElementById("llm");
let history = [];

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function addUser(text) {
  chat.appendChild(element("div", "message user", text));
}

function renderAnswer(data) {
  const box = element("article", "message bot");
  box.dataset.status = data.status;
  const routes = {
    stats: "Calculated from match data",
    lookup: "Found in match text",
    mixed: "Statistics and match text",
    agent: "Agent",
    none: "No answer"
  };
  box.appendChild(element("div", "route", routes[data.route] || data.route));
  box.appendChild(element("p", "answer", data.answer));

  if (data.sources && data.sources.length) {
    const label = data.route === "stats" && data.match_count > data.sources.length
      ? `Some of the ${data.match_count} matches used`
      : data.status === "clarify" ? "Matching games" : "Source matches";
    box.appendChild(element("h2", "sources-title", label));
    const list = element("ul", "sources");
    for (const source of data.sources) {
      const item = element("li");
      const link = element("a", "", source.title);
      link.href = source.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      item.appendChild(link);
      item.appendChild(element("span", "venue", source.venue));
      if (source.text) {
        const details = element("details");
        details.appendChild(element("summary", "", "Show match text"));
        details.appendChild(element("p", "", source.text));
        item.appendChild(details);
      }
      list.appendChild(item);
    }
    box.appendChild(list);
  }

  if (data.trace && data.trace.length) {
    const details = element("details", "trace");
    details.appendChild(element("summary", "", "Show agent steps"));
    const list = element("ol");
    for (const step of data.trace) {
      list.appendChild(element("li", "", `${step.question} — ${step.answer}`));
    }
    details.appendChild(list);
    box.appendChild(details);
  }

  const methods = {
    sql: "SQL",
    llm: "Groq",
    extractive: "Copied from match text",
    rules: "Rules",
    combined: "Combined",
    llm_agent: "Groq agent",
    rule_agent: "Agent without LLM"
  };
  box.appendChild(element(
    "div", "meta",
    `${methods[data.method] || data.method} · ${Math.round(data.latency_ms)} ms`
  ));
  chat.appendChild(box);
}

async function ask(question) {
  question = question.trim();
  if (!question || send.disabled) return;
  addUser(question);
  input.value = "";
  send.disabled = true;
  const pending = element("div", "message bot pending", "Looking for the answer...");
  chat.appendChild(pending);
  pending.scrollIntoView({block: "nearest"});
  try {
    const response = await fetch("/api/ask", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        question,
        mode: agent.checked ? "agent" : "auto",
        use_llm: llm.checked,
        history: history.slice(-10)
      })
    });
    const data = await response.json();
    pending.remove();
    if (!response.ok) {
      const detail = typeof data.detail === "string" ? data.detail : "Check your question and try again.";
      throw new Error(detail);
    }
    renderAnswer(data);
    history.push({role: "user", content: (data.resolved_question || question).slice(0, 2000)});
    history.push({role: "assistant", content: data.answer.slice(0, 2000)});
    history = history.slice(-10);
  } catch (error) {
    pending.remove();
    chat.appendChild(element("div", "message bot error", error.message || "Could not reach the server."));
  } finally {
    send.disabled = false;
    input.focus();
    if (chat.lastElementChild) chat.lastElementChild.scrollIntoView({block: "nearest"});
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  ask(input.value);
});

document.querySelectorAll("[data-question]").forEach((button) => {
  button.addEventListener("click", () => {
    agent.checked = button.dataset.mode === "agent";
    ask(button.dataset.question);
  });
});

document.getElementById("clear").addEventListener("click", () => {
  if (send.disabled) return;
  history = [];
  chat.replaceChildren();
  input.focus();
});

fetch("/api/health").then((response) => response.json()).then((data) => {
  document.getElementById("coverage").textContent =
    `Ask me about ${data.matches.toLocaleString()} IPL matches, from ${data.first_date.slice(0, 4)} to ${data.last_date.slice(0, 4)}.`;
  if (!data.llm_available) {
    llm.checked = false;
    llm.disabled = true;
    llm.parentElement.title = "Groq is not configured. Answers come directly from the data.";
    llm.parentElement.lastChild.textContent = " Groq is not configured";
  }
}).catch(() => {});
