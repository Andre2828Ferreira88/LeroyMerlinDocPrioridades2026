const input = document.getElementById("cnpj");
const resultado = document.getElementById("resultado");
const loading = document.getElementById("loading");

let ultimoCnpj = "";
let timer = null;

function statusClass(texto) {
  const t = (texto || "").toUpperCase();
  return t.includes("COMPLETO") || t.includes("ACEITO")
    ? "status-badge status-ok"
    : "status-badge status-bad";
}

async function consultar() {
  if (!ultimoCnpj.trim()) return;

  loading.classList.remove("hidden");

  try {
    const res = await fetch(`/api/buscar?cnpj=${encodeURIComponent(ultimoCnpj)}`);
    const json = await res.json();

    if (!json.ok) {
      resultado.innerHTML = `<p>${json.erro}</p>`;
      return;
    }

    document.getElementById("estado-inicial")?.classList.add("hidden");

    const dados = json.dados; // ✅ nome correto

    resultado.innerHTML = dados.map(d => {
      if (d.erro) {
        return `
          <div class="card">
            <div class="card-header">
              <h2>${d.cnpj}</h2>
              <span class="status-badge status-bad">NÃO ENCONTRADO</span>
            </div>
          </div>
        `;
      }

      return `
        <div class="card">
          <div class="card-header">
            <h2>${d.cnpj}</h2>
            <span class="${statusClass(d.status_completo)}">
              ${d.status_completo}
            </span>
          </div>

          <div class="card-body">
            <div class="grid">
              <div class="block">
                <div class="label">Status Prestador</div>
                <div class="value">${d.status_prestador}</div>
              </div>

              <div class="block">
                <div class="label">Status Instalador</div>
                <div class="value">${d.status_instalador}</div>
              </div>

              <div class="block">
                <div class="label">Data de verificação</div>
                <div class="value">${d.data_verificacao || "—"}</div>
              </div>

              <div class="block">
                <div class="label">Responsável</div>
                <div class="value">${d.responsavel || "—"}</div>
              </div>

              <div class="block full">
                <div class="label">Observações</div>
                <div class="value">${d.observacao || "—"}</div>
              </div>
            </div>
          </div>
        </div>
      `;
    }).join("");

    resultado.classList.remove("hidden");
  } catch (e) {
    resultado.innerHTML = "<p>Erro ao consultar dados.</p>";
    console.error(e);
  } finally {
    loading.classList.add("hidden");
  }
}

input.addEventListener("input", () => {
  ultimoCnpj = input.value;
  consultar();

  if (timer) clearInterval(timer);
  timer = setInterval(consultar, 15000);
});
