// Supplied interface: learners can focus on the agent in workspace/agent.py.
const $ = id => document.getElementById(id);
let session = null, sessionStart = null, instance = null, cards = false, busy = false;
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
      if (cards && event.name === 'get_booking' && !failed) {
        const card = node('div', undefined, 'itinerary');
        card.append(node('h3', event.result.route), node('div', event.result.day + ' · ' + event.result.flight + ' · Seat ' + event.result.seat));
        $('messages').append(card);
      }
    }
  } else if (event.type === 'metrics') {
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
$('refresh-traces').onclick = async () => {
  try { $('traces').textContent = JSON.stringify({traces: await api('/api/traces'), alerts: await api('/api/alerts')}, null, 2); }
  catch (error) { $('traces').textContent = error.message; }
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
