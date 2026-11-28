// Supplied interface: learners can focus on the agent in workspace/agent.py.
const $ = id => document.getElementById(id);
let session = null, sessionStart = null, instance = null, cards = false, busy = false;
let features = {};
let activePassenger = $('passenger').value;

function node(tag, text, cls) {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  if (cls) el.className = cls;
  return el;
}
function message(text, kind = 'assistant') {
  const el = node('div', text, 'message ' + kind);
  $('messages').append(el);
  el.scrollIntoView({block: 'nearest'});
}
function setBusy(value, status = 'Working…') {
  busy = value;
  for (const id of ['send', 'passenger', 'new-session']) $(id).disabled = value;
  document.querySelectorAll('.quote button').forEach(button => {
    button.disabled = value || button.dataset.resolved === 'true';
  });
  $('status').textContent = value ? status : 'Ready';
}
async function api(path, body) {
  const response = await fetch(path, {
    method: body ? 'POST' : 'GET',
    headers: body ? {'Content-Type': 'application/json'} : {},
    body: body ? JSON.stringify(body) : undefined
  });
  const data = await response.json();
  if (!response.ok) throw Error(data.detail || 'Request failed');
  return data;
}
async function start() {
  // Share initialization if the first message arrives before the page is ready.
  if (sessionStart) return sessionStart;
  const passenger = $('passenger').value;
  sessionStart = api('/api/session', {passenger}).then(data => {
    session = data.session;
    activePassenger = passenger;
    $('messages').replaceChildren();
    $('activity').replaceChildren();
    message('Ask me about your fictional booking. Alex uses ABC123; Sam uses XYZ999.');
  }).catch(error => {
    $('passenger').value = activePassenger;
    throw error;
  }).finally(() => { sessionStart = null; });
  return sessionStart;
}
function details(label, value) {
  const box = node('details');
  box.append(node('summary', label), node('pre', JSON.stringify(value, null, 2)));
  return box;
}
function quote(q) {
  if (!q.quote_id || !q.approval_required) return;
  const quoteSession = session;
  const box = node('div', undefined, 'quote');
  box.append(node('strong', 'Review booking ' + q.reference));
  if (q.kind === 'change') {
    box.append(node('p', `${q.flight.day} · ${q.flight.id}`));
    box.append(node('p', `Extra cost: S$${q.total} (S$${q.fare_difference} fare difference + S$${q.fee} fee).`));
  } else if (q.kind === 'update') {
    box.append(node('p', `Move to seat ${q.seat}. Extra cost: S$${q.total}.`));
  } else {
    box.append(node('p', `Cancel this booking. Refund: S$${q.refund}. Cancellation charge: S$${q.fee}.`));
  }
  box.append(node('p', 'Nothing has changed yet. This quote expires after five minutes.'));
  box.append(details('Inspect the quote data', q));
  for (const accept of [true, false]) {
    const button = node('button', accept ? 'Confirm this exact quote' : 'Decline');
    button.disabled = busy;
    button.onclick = async () => {
      if (busy || button.dataset.resolved === 'true') return;
      setBusy(true, 'Saving your decision…');
      try {
        const result = await api('/api/approve', {session: quoteSession, quote_id: q.quote_id, accept});
        if (accept) {
          const booking = result.booking;
          message(booking.status === 'cancelled'
            ? `Booking ${q.reference} is cancelled.`
            : `Saved: ${q.reference} · ${booking.day} · ${booking.flight} · seat ${booking.seat}.`);
          $('messages').append(details('Inspect the saved record', result));
        } else message('Declined. Booking unchanged.');
        box.querySelectorAll('button').forEach(b => { b.dataset.resolved = 'true'; });
      } catch (error) { message(error.message, 'error'); }
      finally { setBusy(false); }
    };
    box.append(button);
  }
  $('messages').append(box);
}
function onEvent(event) {
  if (event.type === 'answer') message(event.text);
  else if (event.type === 'error') message(event.text, 'error');
  else if (event.type === 'tool_start' || event.type === 'tool_result') {
    const failed = event.type === 'tool_result' && event.result?.error;
    const box = node('div', undefined, failed ? 'tool error' : 'tool');
    box.append(node('strong', event.name + ' · ' + (event.type === 'tool_start' ? 'requested' : 'returned') + (event.transport ? ' · ' + event.transport : '')),
      node('pre', JSON.stringify(event.arguments ?? event.result, null, 2)));
    $('activity').append(box);
    if (failed) message(String(event.result.error), 'error');
    if (event.type === 'tool_result' && event.result && typeof event.result === 'object') {
      quote(event.result);
      renderToolCard(event.name, event.result);
      if (cards && event.name === 'get_booking' && !failed) {
        const card = node('div', undefined, 'itinerary');
        card.append(node('h3', event.result.route), node('div', event.result.day + ' · ' + event.result.flight + ' · Seat ' + event.result.seat));
        $('messages').append(card);
      }
    }
  } else if (event.type === 'metrics' && features.metrics_ui) {
    $('activity').append(node('div', `${event.duration_s}s · ${event.input_tokens} input / ${event.output_tokens} output tokens · cost ${event.estimated_usd === null ? 'not configured' : '$' + event.estimated_usd.toFixed(5)}`, 'metrics'));
  }
}
$('chat').onsubmit = async event => {
  event.preventDefault();
  if (busy) return;
  const text = $('input').value.trim();
  if (!text) return;
  setBusy(true);
  try {
    if (!session || sessionStart) await (sessionStart || start());
    $('input').value = '';
    message(text, 'user');
    const response = await fetch('/api/chat', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({session, message:text})});
    if (!response.ok) throw Error((await response.json()).detail);
    const reader = response.body.getReader(), decoder = new TextDecoder();
    let pending = '';
    while (true) {
      const {value, done} = await reader.read();
      pending += decoder.decode(value, {stream: !done});
      const lines = pending.split('\n');
      pending = lines.pop();
      for (const line of lines) if (line) onEvent(JSON.parse(line));
      if (done) break;
    }
    if (pending.trim()) onEvent(JSON.parse(pending));
  } catch (error) { message(error.message, 'error'); }
  finally { setBusy(false); }
};
async function newSession() {
  if (busy) return;
  setBusy(true, 'Starting conversation…');
  try { await start(); }
  catch (error) { message(error.message, 'error'); }
  finally { setBusy(false); }
}
$('new-session').onclick = newSession;
$('passenger').onchange = newSession;
function flightRecords(result) {
  // MCP returns text content blocks; direct tools return records.
  let values = Array.isArray(result) ? result : (result.flights || []);
  values = values.flatMap(value => {
    if (value?.type !== 'text') return [value];
    try { const parsed = JSON.parse(value.text); return Array.isArray(parsed) ? parsed : (parsed.flights || []); }
    catch { return []; }
  });
  return values.filter(value => value && typeof value.id === 'string' && typeof value.price === 'number' && typeof value.seats === 'number');
}
function renderToolCard(name, result) {
  if (result.error) return;
  const box = node('div', undefined, 'result-card');
  if (features.policy_ui && name === 'search_policy') {
    box.append(node('h3', 'Policy sources'));
    for (const source of result.sources || []) {
      box.append(node('strong', source.title || source.id), node('p', source.text || source.content || ''), node('small', source.id));
    }
    if (!(result.sources || []).length) box.append(node('p', 'No matching source. Ask for more details.'));
  } else if (features.flight_ui && name === 'get_flight_status') {
    box.append(node('h3', 'Flight status'));
    box.append(node('strong', result.id + ' · ' + result.status), node('p', `${result.route} · ${result.day} ${result.time} · Terminal ${result.terminal}`));
  } else if (features.flight_ui && name === 'search_flights') {
    const flights = flightRecords(result);
    box.append(node('h3', 'Flight options'));
    for (const flight of flights) box.append(node('p', `${flight.id} · ${flight.day} ${flight.time} · ${flight.seats} seats · S$${flight.price}`));
    if (!flights.length) box.append(node('p', 'No available flights returned.'));
  } else return;
  box.append(details('Inspect source data', result));
  $('messages').append(box);
}
$('refresh-traces').onclick = async () => {
  try {
    const [runs, alerts] = await Promise.all([api('/api/traces'), api('/api/alerts')]);
    $('traces').replaceChildren();
    if (!runs.length) $('traces').append(node('p', 'No saved runs yet. Send a message, then refresh.'));
    for (const run of runs.slice().reverse()) {
      const box = node('div', undefined, 'run-card');
      box.append(node('strong', `${run.run_id} · ${run.status} · ${run.duration_s}s`), node('p', run.input));
      for (const alert of alerts.filter(a => a.run_id === run.run_id)) box.append(node('p', alert.message + ' · ' + alert.owner, 'error'));
      for (const event of run.events.filter(e => ['tool_start','tool_result','error'].includes(e.type))) {
        const failed = event.type === 'error' || Boolean(event.result?.error);
        box.append(node('p', (event.name || 'Application') + ' → ' + (failed ? 'Failed' : event.type === 'tool_start' ? 'Requested' : 'Returned'), failed ? 'error' : ''));
      }
      box.append(details('Full recorded events', run));
      $('traces').append(box);
    }
  } catch (error) { $('traces').textContent = error.message; }
};
$('refresh-evaluations').onclick = async () => {
  try {
    const reports = await api('/api/evaluations');
    $('evaluations').replaceChildren();
    if (!reports.length) $('evaluations').append(node('p', 'No saved reports. Run uv run workshop.py benchmark or eval in the terminal first.'));
    for (const report of reports) {
      const box = node('details'); box.append(node('summary', report.name));
      for (const row of report.rows) {
        const card = node('div', undefined, 'run-card');
        card.append(node('strong', `${row.configuration} · ${row.case}`));
        card.append(node('p', `${row.expected_tool}: ${row.tool_check ? 'called' : 'missing'} · ${row.duration_s ?? '—'}s`));
        card.append(node('p', `${row.input_tokens ?? 0} input / ${row.output_tokens ?? 0} output tokens`));
        const answer = row.events.filter(e => e.type === 'answer').map(e => e.text).join('\n');
        card.append(node('p', answer || 'No answer recorded.'), details('Inspect evidence', row));
        box.append(card);
      }
      $('evaluations').append(box);
    }
  } catch (error) { $('evaluations').textContent = error.message; }
};
$('refresh-regression').onclick = async () => {
  try {
    const report = await api('/api/regression');
    $('regression').replaceChildren();
    if (!report) { $('regression').append(node('p', 'No saved scorecard yet.')); return; }
    $('regression').append(node('p', report.scope));
    for (const test of report.tests) $('regression').append(node('p', test.result.toUpperCase() + ' · ' + test.test.replace(/^test_\d+_/, '').replaceAll('_', ' '), test.result === 'pass' ? '' : 'error'));
  } catch (error) { $('regression').textContent = error.message; }
};
$('save-config').onclick = async () => {
  try {
    await api('/api/builder', {instructions: $('instructions').value});
    $('config-status').textContent = 'Saved locally. Start a new conversation to compare.';
  } catch (error) { $('config-status').textContent = error.message; }
};
async function poll() {
  try {
    const health = await api('/health');
    if (instance && instance !== health.instance) { location.reload(); return; }
    instance = health.instance;
    cards = health.ui_cards;
    features = health.features || {};
    $('tool-panel').hidden = !features.tool_ui;
    $('stage-hint').hidden = features.tool_ui || health.builder;
    $('trace-panel').hidden = !features.trace;
    $('evaluation-panel').hidden = !features.evaluation_ui;
    $('regression-panel').hidden = !features.regression_ui;
    $('checkpoint').textContent = 'Checkpoint ' + health.checkpoint + ' · ' + health.title;
    $('builder').hidden = !health.builder;
    if (health.load_error) $('status').textContent = health.load_error;
    else if (!health.configured) $('status').textContent = 'Set your API key with: uv run workshop.py configure';
  } catch { $('status').textContent = 'App restarting or stopped. Run: uv run workshop.py run'; }
}
async function initialize() {
  await poll();
  await newSession();
  try {
    const configuration = await api('/api/builder');
    $('instructions').value = configuration.instructions || '';
  } catch { /* Saving still reports any server error next to the form. */ }
}
initialize();
setInterval(poll, 2000);
$('present').onclick = async () => {
  try { if (document.fullscreenElement) await document.exitFullscreen(); else await document.documentElement.requestFullscreen(); }
  catch { $('present').textContent = 'Use browser fullscreen'; }
};
