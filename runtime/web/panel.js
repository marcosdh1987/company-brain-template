"use strict";
const $ = selector => document.querySelector(selector);
const titles = {
  project_review: ["Revisión del proyecto", "Cuenta menciones de PENDING VALIDATION y BLOCKED en la versión publicada."],
  source_review: ["Vigencia de fuentes", "Detecta conexiones que llevan al menos 90 días sin revisión."],
  signal_digest: ["Resumen de señales", "Cuenta observaciones y categorías de las últimas 24 horas en PostgreSQL."]
};
const weekdays = {mon:"Lu", tue:"Ma", wed:"Mi", thu:"Ju", fri:"Vi", sat:"Sá", sun:"Do"};
let token = "";
function logout() {
  token = "";
  $("#panel").hidden = $("#logout").hidden = true;
  $("#login").hidden = false;
  $("#notice").textContent = "";
  $("#cards").replaceChildren();
  $("#history").replaceChildren();
}
async function request(path, body) {
  const options = {headers:{Authorization:"Bearer " + token}};
  if (body) {
    options.method = "POST";
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  const res = await fetch(path, options);
  if (res.status === 401) logout();
  if (!res.ok) throw Error((await res.json()).error);
  return res.json();
}
function handle(action) {
  return async e => {
    e.preventDefault();
    const target = e.currentTarget;
    target.disabled = true;
    $("#notice").textContent = "";
    try { await action(); }
    catch (error) { $("#notice").textContent = error.message || "No se pudo completar la operación."; }
    finally { target.disabled = false; }
  };
}
function card(id, job, index) {
  const el = $("#card").content.firstElementChild.cloneNode(true);
  const find = s => el.querySelector(s);
  find("small").textContent = "TAREA 0" + (index + 1);
  find("span").textContent = job.active ? "Activa · " + job.time : (job.retrying ? "En espera" : "Manual");
  find("span").classList.toggle("on", job.active);
  find("h3").textContent = titles[id][0];
  find("p").textContent = titles[id][1];
  find(".reason").textContent = job.reason;
  find("fieldset").hidden = Boolean(job.reason);
  find(".zone").textContent = job.timezone;
  const hour = find("input");
  hour.value = job.time;
  for (const [day, name] of Object.entries(weekdays)) {
    const label = document.createElement("label");
    const box = document.createElement("input");
    box.type = "checkbox";
    box.value = day;
    box.checked = job.days.includes(day);
    label.append(name, box);
    find(".days").append(label);
  }
  async function change(action, body) {
    await request("/api/jobs/" + id + "/" + action, body);
    await refresh();
  }
  find(".run").onclick = handle(() => change("run", {}));
  find(".pause").hidden = !job.active;
  find(".pause").onclick = handle(() => change("schedule", {enabled:false}));
  find(".save").textContent = job.active ? "Guardar" : "Programar";
  find(".save").onclick = handle(() => change("schedule", {
    enabled:true, time:hour.value,
    days:Array.from(el.querySelectorAll(":checked"), box => box.value)
  }));
  return el;
}
async function refresh() {
  const current = token;
  const data = await request("/api/status");
  if (!current || current !== token) return;
  $("#login").hidden = true;
  $("#panel").hidden = $("#logout").hidden = false;
  $("#revision").textContent = data.unit + " / " + data.revision.slice(0, 8);
  const jobs = Object.entries(data.jobs);
  $("#summary").textContent = jobs.filter(([,j]) => j.active).length + " de " + jobs.length + " tareas programadas";
  $("#cards").replaceChildren(...jobs.map(([id, job], i) => card(id, job, i)));
  const log = $("#history");
  log.replaceChildren();
  if (!data.runs.length) log.textContent = "Todavía no hay ejecuciones. Probá una tarea con «Ejecutar ahora».";
  for (const r of data.runs) {
    const row = document.createElement("div");
    row.className = "row";
    const badge = document.createElement("span");
    badge.className = r.ok ? "on" : "bad";
    badge.textContent = r.ok ? "OK" : "Error";
    const time = document.createElement("time");
    time.textContent = (r.automatic ? "Programada" : "Manual") + " · " + new Date(r.time).toLocaleString();
    row.append(badge, titles[r.job][0] + " · " + r.message, time);
    log.append(row);
  }
}
$("#login").onsubmit = handle(() => {
  token = $("#key").value.trim();
  $("#key").value = "";
  return refresh();
});
$("#logout").onclick = logout;
$("#refresh").onclick = handle(refresh);
$("#copy").onclick = handle(async () => {
  const url = location.origin + "/mcp";
  await navigator.clipboard.writeText(url);
  $("#copy").textContent = "URL copiada";
  setTimeout(() => $("#copy").textContent = "Copiar URL de MCP", 1800);
});
