const { spawn } = require("child_process");
const fs = require("fs");
const http = require("http");

const PORT = 9336;
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const URL = "http://localhost:41000/zh.html";

function get(path) {
  return new Promise((res, rej) => {
    http.get({ host: "127.0.0.1", port: PORT, path }, r => {
      let d = "";
      r.on("data", c => (d += c));
      r.on("end", () => res(d));
    }).on("error", rej);
  });
}

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function main() {
  const chrome = spawn(CHROME, [
    "--headless=new", `--remote-debugging-port=${PORT}`, "--no-first-run",
    "--disable-gpu", "--window-size=1440,900", "--hide-scrollbars",
    "about:blank",
  ], { stdio: "ignore" });
  const ws = {};
  let id = 0;
  const send = (method, params = {}) =>
    new Promise((resolve, reject) => {
      const mid = ++id;
      const timer = setTimeout(() => {
        if (ws.pending[mid]) { delete ws.pending[mid]; reject(new Error("CDP timeout: " + method)); }
      }, 45000);
      ws.pending[mid] = m => { clearTimeout(timer); resolve(m); };
      ws.sock.send(JSON.stringify({ id: mid, method, params }));
    });

  try {
    for (let i = 0; i < 60; i++) {
      try { await get("/json/version"); break; } catch (e) { await sleep(300); }
    }
    const targets = JSON.parse(await get("/json/list"));
    const page = targets.find(t => t.type === "page" && t.webSocketDebuggerUrl);
    ws.pending = {};
    const sock = new WebSocket(page.webSocketDebuggerUrl);
    ws.sock = sock;
    await new Promise((res, rej) => { sock.onopen = res; sock.onerror = rej; });
    sock.onclose = () => { for (const k in ws.pending) { ws.pending[k](new Error("socket closed")); delete ws.pending[k]; } };
    sock.onmessage = e => {
      const m = JSON.parse(e.data);
      if (m.id && ws.pending[m.id]) { ws.pending[m.id](m); delete ws.pending[m.id]; }
    };

    const ev = async expr => {
      const r = await send("Runtime.evaluate", {
        expression: "(" + expr + ")", returnByValue: true, awaitPromise: true,
      });
      if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 500));
      return r.result.result.value;
    };
    const shot = async name => {
      const r = await send("Page.captureScreenshot", { format: "png" });
      fs.writeFileSync(name, Buffer.from(r.result.data, "base64"));
      console.log("shot", name);
    };

    await send("Page.enable");
    await send("Runtime.enable");
    await send("Page.navigate", { url: URL });
    await sleep(4000);

    const counts = await ev(`(() => ({
      title: document.title,
      cards: document.querySelectorAll('.exercise-grid article').length,
      firstNames: [...document.querySelectorAll('.card-name')].slice(0,6).map(n => n.textContent),
      firstTags: [...document.querySelectorAll('.card-tags')][0]?.innerText.replace(/\\n/g,' | '),
      count: document.getElementById('results-count').textContent,
      cats: [...document.querySelectorAll('#category-chips .chip')].map(c => c.textContent),
      equips: [...document.querySelectorAll('#equipment-chips .chip')].slice(0,6).map(c => c.textContent),
      targets: [...document.querySelectorAll('#target-chips .chip')].slice(0,5).map(c => c.textContent),
      summaries: [...document.querySelectorAll('.filter-summary')].map(s => s.textContent),
      ph: document.getElementById('search').placeholder,
    }))()`);
    console.log(JSON.stringify(counts, null, 1));

    console.log("step: zh search");
    // Chinese search
    await ev(`(() => { const s = document.getElementById('search'); s.value = '深蹲'; s.dispatchEvent(new Event('input', {bubbles:true})); return 1 })()`);
    await sleep(1200);
    const zhSearch = await ev(`(() => ({
      n: state.filtered.length,
      sample: state.filtered.slice(0,8).map(e => e.name),
      count: document.getElementById('results-count').textContent,
    }))()`);
    console.log("ZH SEARCH", JSON.stringify(zhSearch, null, 1));
    await shot("shot-zh-search.png");

    console.log("step: en search");
    // English search still works
    await ev(`(() => { const s = document.getElementById('search'); s.value = 'squat'; s.dispatchEvent(new Event('input', {bubbles:true})); return 1 })()`);
    await sleep(1200);
    const enSearch = await ev(`(() => ({ n: state.filtered.length, sample: state.filtered.slice(0,5).map(e => e.name + ' <- ' + e.name_en) }))()`);
    console.log("EN SEARCH", JSON.stringify(enSearch, null, 1));

    await ev(`(() => { const s = document.getElementById('search'); s.value = ''; s.dispatchEvent(new Event('input', {bubbles:true})); return 1 })()`);
    await sleep(1200);
    await shot("shot-zh-grid.png");

    console.log("step: modal");
    // open modal
    await ev(`(() => { document.querySelector('.exercise-grid article').click(); return 1 })()`);
    await sleep(3600);
    const modal = await ev(`(() => ({
      title: document.getElementById('modal-title').textContent,
      meta: document.getElementById('modal-meta').innerText.replace(/\\n+/g,' | '),
      muscles: document.getElementById('modal-muscles').innerText.replace(/\\n+/g,' | '),
      instrLabel: document.querySelector('.modal-instructions-label')?.textContent,
      tabs: [...document.querySelectorAll('.lang-tab')].map(t => t.textContent),
      activeTab: document.querySelector('.lang-tab.active')?.textContent,
      steps: [...document.querySelectorAll('.instruction-step')].slice(0,3).map(li => li.innerText.replace(/\\n/g,' ')),
    }))()`);
    console.log("MODAL", JSON.stringify(modal, null, 1));
    await shot("shot-zh-modal.png");

    console.log("step: db panel");
    // DB panel + exported SQL sanity
    await ev(`(() => { document.getElementById('modal-close').click(); document.getElementById('db-overlay').classList.add('open'); return 1 })()`);
    await sleep(400);
    const db = await ev(`(() => ({
      head: document.querySelector('.db-panel-title').textContent,
      sub: document.querySelector('.db-panel-subtitle').textContent,
      steps: [...document.querySelectorAll('.db-step-title')].map(t => t.textContent),
      copy: document.getElementById('copy-create-btn').textContent,
      sampleInsert: buildInserts(EXERCISES.slice(0,2), 'postgresql').split(String.fromCharCode(10)).find(l => l.startsWith('INSERT')),
    }))()`);
    console.log("DB", JSON.stringify(db, null, 1));
    await shot("shot-zh-dbpanel.png");
  } finally {
    chrome.kill("SIGTERM");
  }
}
main().catch(e => { console.error("FAIL", e); process.exit(1); });
