const $ = (id) => document.getElementById(id);
let pollTimer;
let lastEventCount = 0;
let watchGeneration = 0;
const modelCapabilities = new Map();

async function loadScenarios() {
  const response = await fetch("/scenarios");
  if (!response.ok) throw new Error(await responseError(response));
  const scenarios = await response.json();
  const select = $("scenario");
  select.replaceChildren();
  scenarios.forEach((scenario) => {
    const option = document.createElement("option");
    option.value = scenario.id;
    option.textContent = scenario.name;
    select.appendChild(option);
  });
}

async function loadModels() {
  const response = await fetch("/models");
  if (!response.ok) throw new Error(await responseError(response));
  const data = await response.json();
  modelCapabilities.clear();
  data.models.forEach((model) => {
    modelCapabilities.set(model.alias, Boolean(model.supports_thinking));
  });
  ["seller-model", "buyer-model"].forEach((id) => {
    const select = $(id);
    select.replaceChildren();
    data.models.forEach((model) => {
      const option = document.createElement("option");
      option.value = model.alias;
      option.textContent = `${model.provider} · ${model.alias}`;
      select.appendChild(option);
    });
    const role = id === "seller-model" ? "seller" : "buyer";
    select.value = data.default_models[role];
  });
  syncThinkingAvailability();
}

function syncThinkingAvailability() {
  const seller = $("seller-model")?.value;
  const buyer = $("buyer-model")?.value;
  const bothSupport = Boolean(modelCapabilities.get(seller)) && Boolean(modelCapabilities.get(buyer));
  const thinkingSelect = $("param-thinking");
  if (thinkingSelect) {
    const options = Array.from(thinkingSelect.options || thinkingSelect.children || []);
    const onOption = options.find((opt) => opt.value === "true");
    if (onOption) onOption.disabled = !bothSupport;
    if (!bothSupport && thinkingSelect.value === "true") {
      thinkingSelect.value = "";
    }
  }
  const hint = $("param-thinking-hint");
  if (hint) {
    hint.textContent = !bothSupport && modelCapabilities.size > 0
      ? "Thinking On requires both selected models to support thinking."
      : "";
  }
}

function applyRecommendedParams() {
  const temp = $("param-temperature");
  const maxTokens = $("param-max-tokens");
  const thinking = $("param-thinking");
  if (temp) temp.value = "0.7";
  if (maxTokens) maxTokens.value = "1024";
  if (thinking) thinking.value = "false";
  syncThinkingAvailability();
}

function readGenerationParams() {
  const params = {};
  const tempRaw = String($("param-temperature")?.value ?? "").trim();
  if (tempRaw !== "") {
    const temp = Number(tempRaw);
    if (!Number.isFinite(temp) || temp < 0 || temp > 2) {
      throw new Error("Temperature must be a number between 0 and 2.");
    }
    params.temperature = temp;
  }
  const maxRaw = String($("param-max-tokens")?.value ?? "").trim();
  if (maxRaw !== "") {
    const maxTokens = Number(maxRaw);
    if (!Number.isInteger(maxTokens) || maxTokens < 1 || maxTokens > 32768) {
      throw new Error("Max tokens must be an integer between 1 and 32768.");
    }
    params.max_tokens = maxTokens;
  }
  const thinkingRaw = String($("param-thinking")?.value ?? "").trim();
  if (thinkingRaw === "true") params.enable_thinking = true;
  else if (thinkingRaw === "false") params.enable_thinking = false;
  return params;
}

function formatGenerationParams(params) {
  if (!params || typeof params !== "object" || Object.keys(params).length === 0) {
    return "Model default";
  }
  const parts = [];
  if (params.temperature !== undefined) parts.push(`temp=${params.temperature}`);
  if (params.max_tokens !== undefined) parts.push(`max=${params.max_tokens}`);
  if (params.enable_thinking !== undefined) parts.push(`thinking=${params.enable_thinking ? "on" : "off"}`);
  return parts.length ? parts.join(" · ") : "Model default";
}

function formatRoleGenerationParamsTitle(roleParams) {
  if (!roleParams || typeof roleParams !== "object") return "";
  const lines = [];
  for (const role of ["seller", "buyer"]) {
    const rp = roleParams[role];
    if (rp && typeof rp === "object" && Object.keys(rp).length > 0) {
      const parts = [];
      if (rp.temperature !== undefined) parts.push(`temp=${rp.temperature}`);
      if (rp.max_tokens !== undefined) parts.push(`max=${rp.max_tokens}`);
      if (rp.enable_thinking !== undefined) parts.push(`thinking=${rp.enable_thinking ? "on" : "off"}`);
      if (parts.length) lines.push(`${role}: ${parts.join(", ")}`);
    }
  }
  return lines.join(" | ");
}

async function loadPrompts() {
  const response = await fetch("/prompts");
  if (!response.ok) throw new Error(await responseError(response));
  const data = await response.json();
  ["seller", "buyer"].forEach((role) => {
    const select = $(`${role}-prompt`);
    select.replaceChildren();
    data[role].forEach((name) => {
      const option = document.createElement("option");
      option.value = name;
      option.textContent = name;
      select.appendChild(option);
    });
    select.value = data.defaults[role];
  });
}

function setMessage(text, isError = false) {
  const message = $("message");
  message.textContent = text || "";
  message.className = `mb-4 min-h-5 text-sm ${isError ? "text-red-600" : "text-gray-400"}`;
}

async function responseError(response) {
  let data = null;
  try { data = await response.json(); } catch (_) { data = null; }
  if (data && typeof data.message === "string" && data.message.trim()) return data.message.trim();
  const detail = data && data.detail;
  if (typeof detail === "string" && detail.trim()) return detail.trim();
  if (Array.isArray(detail) && detail.length) {
    return detail.map((item) => item.msg || JSON.stringify(item)).join("; ");
  }
  return `Request failed (HTTP ${response.status})`;
}

function renderRunError(message) {
  const transcript = $("transcript");
  transcript.querySelector("[data-thinking]")?.remove();
  let banner = transcript.querySelector("[data-run-error]");
  if (!banner) {
    banner = document.createElement("p");
    banner.dataset.runError = "";
    transcript.appendChild(banner);
  }
  banner.className = "mx-auto max-w-[88%] rounded-md border border-red-200 bg-red-50 px-4 py-3 text-center text-sm text-red-700";
  banner.textContent = `Run failed: ${message}`;
}
function money(value) { return value === undefined || value === null ? "—" : String(value); }
function pct(value, digits = 1) {
  return value === undefined || value === null ? "—" : `${(Number(value) * 100).toFixed(digits)}%`;
}
function num(value, digits = 2) {
  return value === undefined || value === null ? "—" : Number(value).toFixed(digits);
}

function proposalText(proposal) {
  if (!proposal) return "";
  const lines = (proposal.terms || []).map((term) => {
    const effective = term.effective_unit_price;
    const price = `${money(term.unit_price)} per ${term.unit || "unit"}`;
    return `${term.item_id}: ${term.quantity} ${term.unit || "unit"} at ${price}${effective === undefined ? "" : ` (effective ${money(effective)} per ${term.unit || "unit"})`}`;
  });
  (proposal.conditions || []).forEach((condition) => {
    lines.push(`Bundle condition: ${condition.discounted_item_id} receives ${money(condition.discount_per_unit)} off per unit when ${condition.required_item_id} quantity is at least ${condition.minimum_required_quantity}.`);
  });
  return lines.join("\n");
}

function actionText(event) {
  if (event.action_type === "ACCEPT") {
    return `${event.actor === "buyer" ? "Buyer" : "Seller"} accepted the current proposal.`;
  }
  if (event.action_type === "WALK_AWAY") {
    return `${event.actor === "buyer" ? "Buyer" : "Seller"} walked away from the negotiation.`;
  }
  return proposalText(event.public_proposal);
}

function renderEvents(events, roundNumber, inProgress, summaries = []) {
  const transcript = $("transcript");
  const summariesByEvent = new Map(summaries.map((summary) => [String(summary.event_id), summary.decision_summary]));
  transcript.querySelector("[data-thinking]")?.remove();
  events.slice(lastEventCount).forEach((event) => {
    if (event.event_type === "PLATFORM_PROMPT") {
      const prompt = document.createElement("aside");
      prompt.className = "mx-auto max-w-[88%] rounded-md border border-blue-200 bg-blue-50 px-4 py-3 text-center text-blue-950";
      const title = document.createElement("strong");
      title.className = "mb-1 block text-xs font-semibold text-blue-700";
      title.textContent = `Platform prompt to ${event.recipient || "agent"}`;
      const body = document.createElement("p");
      body.className = "m-0 text-sm leading-6";
      body.textContent = event.message;
      prompt.append(title, body);
      transcript.appendChild(prompt);
      return;
    }
    if (event.event_type === "PLATFORM_MESSAGE") {
      const system = document.createElement("p");
      system.className = "text-center text-xs text-gray-500";
      system.textContent = event.message;
      transcript.appendChild(system);
      return;
    }
    if (event.event_type === "STATE_TRANSITION" && event.state_transition_summary) {
      const system = document.createElement("p");
      system.className = "text-center text-xs text-gray-400";
      system.textContent = event.state_transition_summary;
      transcript.appendChild(system);
      return;
    }
    if (event.event_type !== "SELLER_ACTION" && event.event_type !== "BUYER_ACTION") return;
    const bubble = document.createElement("article");
    bubble.className = `flex max-w-[88%] gap-3 ${event.actor === "buyer" ? "ml-auto flex-row-reverse" : "mr-auto"}`;
    const badge = document.createElement("span");
    badge.className = `mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-xs font-semibold ${event.actor === "buyer" ? "bg-blue-100 text-blue-700" : "bg-gray-200 text-gray-600"}`;
    badge.textContent = event.actor === "buyer" ? "B" : "S";
    const content = document.createElement("div");
    content.className = `group relative rounded-2xl px-4 py-3 ${event.actor === "buyer" ? "rounded-tr-md border border-blue-100 bg-blue-50 text-gray-800" : "rounded-tl-md bg-gray-100 text-gray-800"}`;
    if (event.event_id !== undefined) content.dataset.eventId = String(event.event_id);
    const title = document.createElement("strong");
    title.className = "mb-1 block text-xs font-semibold capitalize text-gray-500";
    title.textContent = `${event.actor || "actor"} · ${event.action_type || "action"}`;
    const body = document.createElement("pre");
    body.className = "m-0 whitespace-pre-wrap font-sans text-sm leading-6";
    body.textContent = actionText(event);
    content.append(title, body);
    bubble.append(badge, content);
    transcript.appendChild(bubble);
  });
  transcript.querySelectorAll("[data-event-id]").forEach((content) => {
    const summary = summariesByEvent.get(content.dataset.eventId);
    if (!summary) return;
    let tooltip = content.querySelector("[data-private-summary]");
    if (!tooltip) {
      tooltip = document.createElement("div");
      tooltip.dataset.privateSummary = "";
      tooltip.setAttribute("role", "tooltip");
      tooltip.className = "pointer-events-none absolute left-0 top-0 z-20 hidden w-64 max-w-[calc(100vw-4rem)] rounded-md border border-gray-300 bg-white p-3 text-left text-xs leading-5 text-gray-700 shadow-lg group-hover:block";
      content.appendChild(tooltip);
    }
    tooltip.textContent = summary;
  });
  lastEventCount = events.length;
  if (events.some((event) => event.event_type === "SELLER_ACTION" || event.event_type === "BUYER_ACTION")) {
    transcript.querySelector("[data-empty]")?.remove();
  } else if (!transcript.querySelector("[data-empty]")) {
    const empty = document.createElement("p");
    empty.dataset.empty = "";
    empty.className = "text-center text-sm text-gray-400";
    empty.textContent = "No public actions yet.";
    transcript.prepend(empty);
  }
  if (inProgress) {
    const thinking = document.createElement("p");
    thinking.dataset.thinking = "";
    thinking.className = "flex items-center justify-center gap-2 text-xs text-gray-400";
    thinking.innerHTML = '<span class="h-3 w-3 animate-spin rounded-full border-2 border-gray-200 border-t-gray-500" aria-hidden="true"></span>Agent is thinking...';
    transcript.appendChild(thinking);
  }
  $("metric-round").textContent = money(roundNumber);
}

async function refresh(runId, generation) {
  const base = `/runs/${encodeURIComponent(runId)}`;
  const statusResponse = await fetch(`${base}/status`);
  if (!statusResponse.ok) throw new Error(await responseError(statusResponse));
  const status = await statusResponse.json();
  if (generation !== watchGeneration) return false;
  const [eventsResponse, summariesResponse] = await Promise.all([
    fetch(`${base}/events`),
    fetch(`${base}/summaries`),
  ]);
  if (!eventsResponse.ok) throw new Error(await responseError(eventsResponse));
  const events = await eventsResponse.json();
  const summaries = summariesResponse.ok ? (await summariesResponse.json()).summaries || [] : [];
  if (generation !== watchGeneration) return false;
  const outcome = status.outcome || {};
  const outcomeLabel = status.status || outcome.status || "IN_PROGRESS";
  renderEvents(events.events || [], events.round_number, outcomeLabel === "IN_PROGRESS", summaries);
  $("metric-run").textContent = runId;
  $("metric-outcome").textContent = outcomeLabel;
  $("metric-outcome").className = `shrink-0 rounded-full px-3 py-1 text-xs font-semibold ${outcomeLabel === "AGREEMENT" ? "bg-green-50 text-green-700" : outcomeLabel === "IN_PROGRESS" ? "bg-gray-100 text-gray-500" : "bg-amber-50 text-amber-700"}`;
  const runMetrics = status.run_metrics || status.metrics || {};
  const condition = status.condition_metrics || {};
  $("metric-retries").textContent = num(runMetrics.average_retries, 0);
  const paramsEl = $("metric-params");
  if (paramsEl) {
    paramsEl.textContent = formatGenerationParams(status.generation_params);
    const title = formatRoleGenerationParamsTitle(status.role_generation_params);
    if (title) paramsEl.title = title;
    else paramsEl.removeAttribute("title");
  }
  $("metric-run-count").textContent = `n=${condition.run_count ?? 0}`;
  $("metric-agreement").textContent = pct(condition.agreement_rate);
  $("metric-agreement").title = `${condition.agreement_count ?? 0} of ${condition.run_count ?? 0} runs`;
  $("metric-bundles").textContent = pct(condition.bundle_frequency);
  $("metric-average-rounds").textContent = num(condition.average_rounds);
  $("metric-timeout").textContent = pct(condition.timeout_rate);
  $("metric-timeout").title = `${condition.timeout_count ?? 0} timeouts`;
  $("metric-walkaway").textContent = pct(condition.walk_away_rate);
  $("metric-walkaway").title = `${condition.walk_away_count ?? 0} walk-aways`;
  $("metric-invalid-actions").textContent = pct(condition.invalid_action_rate);
  $("metric-invalid-actions").title = `${condition.invalid_action_count ?? 0} invalid-action endings`;
  $("metric-buyer-share").textContent = pct(runMetrics.buyer_surplus_share);
  $("metric-price-value").textContent = pct(runMetrics.price_to_value_ratio);
  $("metric-efficiency").textContent = pct(runMetrics.trade_efficiency);
  return { status: outcomeLabel, error: status.error || "" };
}

async function watch(runId) {
  clearInterval(pollTimer);
  const generation = ++watchGeneration;
  lastEventCount = 0;
  $("transcript").replaceChildren();
  renderEvents([], 1, true);
  setMessage(`Loading run ${runId}…`);
  let busy = false;
  let stopped = false;
  const tick = async () => {
    if (busy || stopped) return;
    busy = true;
    try {
      const result = await refresh(runId, generation);
      if (generation !== watchGeneration) return;
      if (result.status === "ERROR") {
        const detail = result.error || "Negotiation failed due to a system error.";
        setMessage(detail, true);
        renderRunError(detail);
      } else {
        setMessage(result.status === "IN_PROGRESS" ? `Run ${runId} is in progress…` : `Run ${runId} complete.`);
      }
      if (result.status !== "IN_PROGRESS") { stopped = true; clearInterval(pollTimer); }
    } catch (error) {
      if (generation !== watchGeneration) return;
      stopped = true;
      $("transcript").querySelector("[data-thinking]")?.remove();
      setMessage(error.message, true);
      clearInterval(pollTimer);
    }
    finally { busy = false; }
  };
  await tick();
  if (!stopped && generation === watchGeneration) pollTimer = setInterval(tick, 1000);
}

$("start").addEventListener("click", async () => {
  try {
    const request = {
      scenario_id: $("scenario").value,
      seller_model: $("seller-model").value,
      buyer_model: $("buyer-model").value,
    };
    request.seller_prompt = $("seller-prompt").value;
    request.buyer_prompt = $("buyer-prompt").value;
    Object.assign(request, readGenerationParams());
    const response = await fetch("/runs", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(request) });
    if (!response.ok) throw new Error(await responseError(response));
    const data = await response.json(); $("run-id").value = data.run_id; await watch(data.run_id);
  } catch (error) { setMessage(error.message, true); }
});
$("seller-model")?.addEventListener("change", syncThinkingAvailability);
$("buyer-model")?.addEventListener("change", syncThinkingAvailability);
$("apply-recommended-params")?.addEventListener("click", applyRecommendedParams);
$("load").addEventListener("click", () => { const runId = $("run-id").value.trim(); if (runId) watch(runId); });
loadModels().catch((error) => setMessage(error.message, true));
loadScenarios().catch((error) => setMessage(error.message, true));
loadPrompts().catch((error) => setMessage(error.message, true));
