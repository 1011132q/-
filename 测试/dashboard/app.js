(function(){
  const params = new URLSearchParams(location.search);
  const isOpsMode = params.get('mode') === 'ops';
  const srcParam = params.get('src');
  const baseCandidates = srcParam ? [srcParam] : ['./artifacts_latest', '../artifacts_latest'];
  let resolvedBase = null;

  const $ = (id) => document.getElementById(id);
  const setText = (id, text) => { const el = $(id); if (el) el.textContent = text; };

  function setGateBadge(pass) {
    const el = $('gateStatus');
    if (!el) return;
    el.classList.remove('status-neutral', 'status-pass', 'status-fail');
    if (pass === true) { el.classList.add('status-badge','status-pass'); el.textContent = '一切正常'; }
    else if (pass === false) { el.classList.add('status-badge','status-fail'); el.textContent = '需要处理'; }
    else { el.classList.add('status-badge','status-neutral'); el.textContent = '检查中...'; }
  }

  async function fetchJson(path) {
    const res = await fetch(path, { cache: 'no-store' });
    if (!res.ok) throw new Error(`请求失败: ${path} ${res.status}`);
    return await res.json();
  }
  async function fetchText(path) {
    const res = await fetch(path, { cache: 'no-store' });
    if (!res.ok) throw new Error(`请求失败: ${path} ${res.status}`);
    return await res.text();
  }

  async function fetchWithFallback(fetcher, file){
    const bases = resolvedBase ? [resolvedBase] : baseCandidates;
    let lastErr = null;
    for (const b of bases){
      try {
        const data = await fetcher(`${b}/${file}`);
        if (!resolvedBase) resolvedBase = b;
        return data;
      } catch(e){ lastErr = e; }
    }
    throw lastErr || new Error('无法读取数据');
  }
  const fetchJsonFB = (file) => fetchWithFallback(fetchJson, file);
  const fetchTextFB = (file) => fetchWithFallback(fetchText, file);

  function parseJunit(xmlText){
    const dom = new DOMParser().parseFromString(xmlText, 'text/xml');
    const suite = dom.querySelector('testsuite');
    if (!suite) throw new Error('未找到 testsuite');
    const tests = Number(suite.getAttribute('tests') || '0');
    const failures = Number(suite.getAttribute('failures') || '0');
    const time = suite.getAttribute('time') || '-';

    let version = '-';
    dom.querySelectorAll('testsuite > properties > property').forEach(p => {
      const name = p.getAttribute('name');
      const value = p.getAttribute('value');
      if (name === 'version') version = value;
    });

    const passRate = tests > 0 ? Math.round((1 - failures / tests) * 100) : 100;

    const failedCases = [];
    dom.querySelectorAll('testsuite > testcase').forEach(tc => {
      const failure = tc.querySelector('failure, error');
      if (failure) {
        const classname = tc.getAttribute('classname') || '';
        const name = tc.getAttribute('name') || '';
        const msg = failure.getAttribute('message') || failure.textContent || '';
        failedCases.push({ classname, name, message: msg.trim() });
      }
    });

    return { tests, failures, time, version, passRate, failedCases };
  }

  function renderIssuesFromSpec(rep){
    const agg = rep?.fail_reasons_aggregate || {};
    const keys = Object.keys(agg);
    const ul = $('issuesList');
    if (!ul) return 0;
    ul.innerHTML = '';
    if (keys.length === 0) return 0;
    keys.sort();
    keys.forEach(k => {
      const li = document.createElement('li');
      li.textContent = `${k}：${agg[k]} 项`;
      ul.appendChild(li);
    });
    return keys.length;
  }

  function renderFailedCases(failedCases){
    const wrap = $('failDetails');
    const ul = $('failedList');
    if (!wrap || !ul) return 0;
    ul.innerHTML = '';
    if (!failedCases || failedCases.length === 0) { wrap.style.display = 'none'; return 0; }
    failedCases.forEach(c => {
      const li = document.createElement('li');
      li.textContent = `${c.classname ? c.classname + ' · ' : ''}${c.name}：${c.message}`;
      ul.appendChild(li);
    });
    wrap.style.display = '';
    return failedCases.length;
  }

  function setTechLinks(base){
    if (!base) return;
    const tech = document.querySelector('.tech-links');
    if (!tech) return;
    const links = tech.querySelectorAll('a');
    if (links[0]) links[0].href = `${base}/quality_gate_summary.json`;
    if (links[1]) links[1].href = `${base}/junit.xml`;
  }

  async function load(){
    try {
      const now = new Date();
      setText('lastCheck', now.toLocaleString());

      setGateBadge(null);
      setText('statusMessage', '正在检查项目状态...');

      const gate = await fetchJsonFB('quality_gate_summary.json').catch(()=>null);
      const pass = gate ? !!gate.pass : null;
      setGateBadge(pass);
      setText('statusMessage', pass === true ? '当前版本可继续推进' : (pass === false ? '请先处理以下问题后再推进' : '无法获取状态'));

      let junitInfo = null;
      try {
        const junitText = await fetchTextFB('junit.xml');
        junitInfo = parseJunit(junitText);
        setText('suiteVersion', junitInfo.version);
        setText('passRate', junitInfo.passRate + '%');
      } catch {}

      let issuesCount = 0;
      try {
        const rep = await fetchJsonFB('spec_alignment_report.json');
        issuesCount = renderIssuesFromSpec(rep);
      } catch {}

      const failedCount = junitInfo?.failedCases ? renderFailedCases(junitInfo.failedCases) : 0;

      const details = $('detailsSection');
      const issuesBox = $('issuesSummary');
      if (details && issuesBox) {
        if (pass === false || issuesCount > 0 || failedCount > 0) {
          details.style.display = '';
          issuesBox.style.display = issuesCount > 0 ? '' : 'none';
        } else {
          details.style.display = 'none';
        }
      }

      const tech = $('techSection');
      if (tech) tech.style.display = isOpsMode ? '' : 'none';

      if (resolvedBase) setTechLinks(resolvedBase);
    } catch (e) {
      console.error(e);
      setText('statusMessage', '加载失败：' + e.message);
    }
  }

  document.getElementById('refreshBtn')?.addEventListener('click', load);
  document.getElementById('refreshBtn2')?.addEventListener('click', load);
  window.addEventListener('load', load);
})();