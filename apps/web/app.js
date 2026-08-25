const labels = {
  recruitment: "Recolocação",
  legal: "Jurídico",
  fiscal: "Fiscal/contábil",
  personal: "Pessoal",
  other: "Outros",
};

async function request(path) {
  const response = await fetch(`/api/v1${path}`);
  if (!response.ok) throw new Error(`Falha HTTP ${response.status}`);
  return response.json();
}

function formatDate(value) {
  if (!value) return "Sem prazo";
  return new Intl.DateTimeFormat("pt-BR", { dateStyle: "medium", timeStyle: "short" }).format(new Date(value));
}

async function loadDashboard() {
  const healthNode = document.querySelector("#health");
  const listNode = document.querySelector("#subject-list");
  try {
    const [health, summary, subjects] = await Promise.all([
      request("/health"),
      request("/dashboard/summary"),
      request("/subjects"),
    ]);
    healthNode.textContent = `API ${health.status} · ${health.environment}`;
    healthNode.className = "status ok";
    document.querySelector("#contacts").textContent = summary.contacts;
    document.querySelector("#conversations").textContent = summary.conversations;
    document.querySelector("#messages").textContent = summary.messages;
    document.querySelector("#subjects").textContent = summary.active_subjects;
    document.querySelector("#high-priority").textContent = summary.high_priority_subjects;

    document.querySelector("#domains").innerHTML = Object.entries(summary.domains)
      .filter(([, value]) => value > 0)
      .map(([key, value]) => `<div class="domain-row"><span>${labels[key] ?? key}</span><strong>${value}</strong></div>`)
      .join("");

    listNode.innerHTML = subjects.map((subject) => `
      <article class="item">
        <div>
          <h3>${subject.title}</h3>
          <p>${subject.summary ?? "Sem resumo"}</p>
          <div class="badges">
            <span class="badge">${labels[subject.domain] ?? subject.domain}</span>
            <span class="badge ${subject.priority}">${subject.priority}</span>
            <span class="badge">${subject.status}</span>
          </div>
        </div>
        <div><strong>${formatDate(subject.due_at)}</strong></div>
      </article>`).join("");
  } catch (error) {
    healthNode.textContent = "API indisponível";
    healthNode.className = "status error";
    listNode.innerHTML = `<p class="error-message">${error.message}</p>`;
  }
}

document.querySelector("#refresh").addEventListener("click", loadDashboard);
loadDashboard();
