'use strict';
const $ = id => document.getElementById(id);
const state = {
  connected: false, pending: false, polling: false, mode: 'train', dataset: null,
  weights: {train: null, eval: null}, outputReady: true, forms: {}, data: null,
  selectedId: '', timer: null, browserTarget: '', browserData: null,
  matrixKey: '', matrixUrl: '', refreshSeconds: 30, notice: '', error: false,
};
const fieldLabels = {
  backbone: 'Backbone', teacher: 'Teacher', weight_mode: 'Weight mode', device: 'Device',
  seed: 'Seed', epochs: 'Epochs', image_size: 'Image size', batch_size: 'Batch size',
  workers: 'Workers', amp: 'AMP', ema: 'EMA', optimizer: 'Optimizer', lr: 'Learning rate',
  backbone_lr: 'Backbone LR', weight_decay: 'Weight decay', scheduler: 'Scheduler',
  warmup: 'Warmup steps', augmentation: 'Augmentation', run_name: 'Run name (optional)',
  split: 'Dataset split', conf_threshold: 'Confidence', iou_threshold: 'Match IoU',
};
const number = value => typeof value === 'number' && Number.isFinite(value);
const format = value => number(value) ? value.toFixed(4) : '—';
const node = (tag, text, className) => {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  if (className) el.className = className;
  return el;
};
function notice(message, error = false) {
  state.notice = message; state.error = error;
  $('notice').textContent = message;
  $('notice').className = error ? 'error' : 'good';
}
async function api(route, payload = {}, blob = false) {
  const response = await fetch(`/api/${route}`, {
    method: 'POST', headers: {'Content-Type': 'application/json', 'X-Trainer-Token': $('token').value},
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    const result = await response.json();
    throw new Error(result.error || `Request failed (${response.status})`);
  }
  return blob ? response.blob() : response.json();
}
async function perform(action) {
  if (state.pending) return;
  state.pending = true; updateUIState();
  try { await action(); } catch (error) { notice(error.message, true); }
  finally { state.pending = false; updateUIState(); }
}
function createFields(mode, defaults) {
  const container = $(`${mode}-fields`);
  container.replaceChildren();
  state.forms[mode] = {...defaults[mode]};
  const choices = {
    backbone: defaults.backbones, teacher: defaults.teachers,
    weight_mode: [[0, 'From scratch'], [3, 'Fine-tune checkpoint'], [2, 'Resume checkpoint']],
    optimizer: ['AdamW'], scheduler: ['cosine'], split: ['val', 'test'],
  };
  for (const [key, value] of Object.entries(defaults[mode])) {
    const label = node('label', fieldLabels[key]);
    if (['backbone', 'teacher', 'weight_mode', 'run_name', 'device'].includes(key)) label.className = 'wide';
    const input = node(choices[key] ? 'select' : 'input');
    input.id = `${mode}-${key}`;
    if (choices[key]) {
      for (const item of choices[key]) {
        const [val, title] = Array.isArray(item) ? item : [item, item];
        const option = node('option', title); option.value = val; input.append(option);
      }
      input.value = value;
    } else if (typeof value === 'boolean') {
      input.type = 'checkbox'; input.checked = value; label.className = 'check';
    } else {
      input.type = typeof value === 'number' ? 'number' : 'text';
      input.value = value;
      if (input.type === 'number') {
        input.min = ['epochs', 'image_size', 'batch_size'].includes(key) ? '1' : '0';
        input.step = ['lr', 'backbone_lr', 'weight_decay', 'conf_threshold', 'iou_threshold'].includes(key) ? 'any' : '1';
        if (key.endsWith('threshold')) input.max = '1';
      }
    }
    input.addEventListener('input', () => {
      state.forms[mode][key] = input.type === 'checkbox' ? input.checked
        : typeof value === 'number' ? Number(input.value) : input.value;
      updateUIState();
    });
    label.append(input); container.append(label);
  }
}
function updateUIState() {
  const active = state.data?.active;
  const busy = !!active;
  const locked = !state.connected || state.pending || busy;
  $('settings').disabled = locked;
  for (const element of document.querySelectorAll('.paths input,.paths button')) element.disabled = locked;
  $('connect').disabled = state.pending;
  $('refresh').disabled = !state.connected || state.pending;
  $('connection').textContent = state.connected ? 'CONNECTED' : 'DISCONNECTED';
  $('connection').className = `badge ${state.connected ? 'good' : 'warn'}`;
  const data = state.dataset;
  const trainReady = data?.splits.includes('train') && data?.splits.includes('val')
    && (state.forms.train?.weight_mode === 0 || !!state.weights.train);
  const evalReady = !!state.weights.eval && data?.splits.includes(state.forms.eval?.split);
  $('run').disabled = locked || !state.outputReady || !(state.mode === 'train' ? trainReady : evalReady);
  $('stop').disabled = !state.connected || state.pending || !state.data?.can_stop;
  $('run').textContent = `Run ${state.mode === 'train' ? 'Train' : 'Eval'}`;
  $('settings-title').textContent = `${state.mode === 'train' ? 'Train' : 'Eval'} settings`;
  $('train-fields').hidden = state.mode !== 'train'; $('eval-fields').hidden = state.mode !== 'eval';
  for (const tab of document.querySelectorAll('[data-mode]')) tab.classList.toggle('active', tab.dataset.mode === state.mode);
  $('hud-dataset').textContent = data ? `Ready · ${data.names.length} classes` : 'Not selected';
  $('hud-dataset').className = data ? 'good' : 'warn';
  $('hud-classes').textContent = data ? `${data.splits.join(' / ')} · ${data.names.join(', ')}` : 'Select a server folder';
  const scratch = state.forms.train?.weight_mode === 0;
  $('hud-train').textContent = scratch ? (state.weights.train ? 'Checkpoint not used' : 'From scratch')
    : state.weights.train ? (state.forms.train.weight_mode === 3 ? 'Fine-tune ready' : 'Resume ready') : 'Checkpoint required';
  $('hud-train').className = scratch || state.weights.train ? 'good' : 'warn';
  $('hud-train-path').textContent = state.weights.train?.path || 'No checkpoint selected';
  $('hud-eval').textContent = state.weights.eval ? 'Ready' : 'Not selected';
  $('hud-eval').className = state.weights.eval ? 'good' : 'warn';
  $('hud-eval-path').textContent = state.weights.eval?.path || 'Checkpoint required';
  const last = active || state.data?.job;
  $('hud-execution').textContent = last ? `${last.mode.toUpperCase()} · ${last.status}` : 'Idle';
  $('hud-execution').className = last?.status === 'failed' ? 'error' : active ? 'warn' : 'good';
  $('hud-job').textContent = active?.status === 'detached' ? 'Worker belongs to a previous server session' : last?.name || 'All computation runs on the server';
}
function drawChart(id, series, fixedY = false, epochAxis = false) {
  const svg = $(id), ns = 'http://www.w3.org/2000/svg';
  svg.replaceChildren(); svg.setAttribute('viewBox', '0 0 600 250');
  const add = (tag, attributes, text) => {
    const el = document.createElementNS(ns, tag);
    for (const [key, value] of Object.entries(attributes)) el.setAttribute(key, value);
    if (text !== undefined) el.textContent = text;
    svg.append(el); return el;
  };
  const points = series.flatMap(s => s.points.filter(p => number(p[0]) && number(p[1])));
  if (!points.length) { add('text', {x: 300, y: 125, fill: '#9ca5b3', 'text-anchor': 'middle', 'font-size': 14}, 'Waiting for metrics'); return; }
  const xmax = Math.max(1, ...points.map(p => p[0]));
  const ymax = fixedY ? 1 : Math.max(.001, ...points.map(p => p[1])) * 1.08;
  for (let i = 0; i <= 4; i++) {
    const y = 215 - i * 48;
    add('line', {x1: 56, y1: y, x2: 585, y2: y, stroke: '#30353e', 'stroke-width': 1});
    add('text', {x: 47, y: y + 4, fill: '#9ca5b3', 'text-anchor': 'end', 'font-size': 11}, (i * ymax / 4).toFixed(2));
    add('text', {x: 56 + i * 529 / 4, y: 238, fill: '#9ca5b3', 'text-anchor': 'middle', 'font-size': 11}, epochAxis ? String(Math.round(i * xmax / 4)) : (i * xmax / 4).toFixed(2));
  }
  for (const line of series) {
    let drawing = '', previous = false;
    for (const [x, y] of line.points) {
      if (!number(x) || !number(y)) { previous = false; continue; }
      drawing += `${previous ? 'L' : 'M'}${56 + x / xmax * 529},${215 - y / ymax * 192} `;
      previous = true;
    }
    add('path', {d: drawing, fill: 'none', stroke: line.color, 'stroke-width': 2});
    if (line.points.length === 1 && number(line.points[0][1])) {
      const [x,y] = line.points[0]; add('circle', {cx: 56+x/xmax*529, cy: 215-y/ymax*192, r: 3, fill: line.color});
    }
  }
}
function renderReport() {
  const result = state.data, report = result?.job?.mode === state.mode ? result.report : null;
  $('reports').hidden = !report;
  $('eval-empty').hidden = state.mode !== 'eval' || !!report;
  if (!report) return;
  $('report-source').textContent = result.job.mode === 'train' ? 'Best checkpoint · final validation' : 'Evaluation results';
  const selected = Number($('curve-class').value);
  $('curve-class').replaceChildren(...['All classes', ...report.classes.map(row => row.name)].map((name, i) => {
    const option = node('option', name); option.value = i; return option;
  }));
  $('curve-class').value = Math.min(selected, report.classes.length);
  const curve = report.curves[$('curve').value];
  const index = Number($('curve-class').value) - 1;
  const values = curve?.y[index < 0 ? report.classes.length : index] || [];
  drawChart('curve-chart', [{color: '#61d99a', points: (curve?.x || []).map((x, i) => [x, values[i]])}], true);
  $('curve-axis').textContent = $('curve').value === 'PR' ? 'Recall / Precision' : `Confidence / ${$('curve').value}`;
  $('performance').replaceChildren(...report.classes.map(row => {
    const tr = node('tr');
    for (const key of ['name', 'images', 'instances', 'precision', 'recall', 'f1', 'ap50', 'map']) {
      tr.append(node('td', ['name','images','instances'].includes(key) ? String(row[key]) : format(row[key])));
    }
    return tr;
  }));
  const file = `${result.job.mode === 'train' ? 'validation/' : ''}confusion_matrix${$('normalized').checked ? '_normalized' : ''}.png`;
  const key = `${result.job.id}/${file}`;
  $('matrix-empty').hidden = result.artifacts.includes(file);
  $('matrix').hidden = !result.artifacts.includes(file);
  if (state.matrixKey === key || !result.artifacts.includes(file)) return;
  state.matrixKey = key;
  api('artifact', {id: result.job.id, name: file}, true).then(blob => {
    if (state.matrixKey !== key) return;
    if (state.matrixUrl) URL.revokeObjectURL(state.matrixUrl);
    state.matrixUrl = URL.createObjectURL(blob); $('matrix').src = state.matrixUrl;
  }).catch(error => { state.matrixKey = ''; notice(error.message, true); });
}
function renderDashboard() {
  const result = state.data;
  const job = result?.job?.mode === state.mode ? result.job : null;
  const metrics = job ? result.metrics : {};
  const rows = metrics.rows || [], latest = rows.at(-1) || {};
  $('run-title').textContent = job ? `${job.name} · ${job.status}` : 'Ready to configure';
  $('run-path').textContent = job?.run_dir || 'Results are saved on the execution computer';
  const progress = $('progress');
  if (job?.mode === 'eval' && ['starting','running','stopping','detached'].includes(job.status)) progress.removeAttribute('value');
  else progress.value = job?.mode === 'train' ? Math.min(100, 100*(metrics.epoch || 0)/(metrics.total_epochs || 1)) : job?.status === 'completed' ? 100 : 0;
  $('progress-label').textContent = job?.mode === 'train' ? `Epoch ${metrics.epoch || 0} / ${metrics.total_epochs || 0}` : job ? job.status : 'Waiting for a run';
  const evaluation = job ? (result.evaluation.metrics || result.evaluation) : {};
  const p = evaluation.precision, r = evaluation.recall;
  const f1 = number(p) && number(r) ? (p+r ? 2*p*r/(p+r) : 0) : null;
  const cards = state.mode === 'train' ? [
    ['LOSS', format(latest.train_loss)], ['mAP', format(latest.map)], ['mAP50', format(latest.map50)],
    ['PRECISION', format(latest.test_precision)], ['RECALL', format(latest.test_recall)], ['F1', format(latest.f1)],
    ['LEARNING RATE', number(latest.train_lr) ? latest.train_lr.toExponential(2) : '—'], ['EPOCH', `${metrics.epoch || 0} / ${metrics.total_epochs || 0}`],
  ] : [['mAP',format(evaluation.coco_eval_bbox?.[0])], ['mAP50',format(evaluation.coco_eval_bbox?.[1])], ['PRECISION',format(p)], ['RECALL',format(r)], ['F1',format(f1)], ['CLASSES',String(result?.report?.classes?.length || '—')]];
  $('cards').replaceChildren(...cards.map(([label,value]) => { const card=node('article',undefined,'card'); card.append(node('small',label),node('strong',value)); return card; }));
  $('train-charts').hidden = state.mode !== 'train';
  drawChart('loss-chart', [{color:'#61d99a',points:rows.map(row=>[row.epoch+1,row.train_loss])}], false, true);
  drawChart('metric-chart', [['map','#61d99a'],['map50','#78aafa'],['f1','#edbb70']].map(([key,color])=>({color,points:rows.map(row=>[row.epoch+1,row[key]])})), true, true);
  const consoleView = $('console');
  const atEnd = consoleView.scrollHeight - consoleView.scrollTop - consoleView.clientHeight < 40;
  // tqdm replaces its current line with CR; keep newlines and the latest update.
  const consoleText = (result?.console || '').replace(/\r\n/g, '\n').split('\n')
    .map(line => line.replace(/\r+$/, '').split('\r').at(-1)).join('\n');
  consoleView.textContent = job ? consoleText || 'Waiting for process output…' : 'No process output yet.';
  if (atEnd) consoleView.scrollTop = consoleView.scrollHeight;
  $('history').replaceChildren(...(result?.history || []).map(item => { const option=node('option',`${item.mode.toUpperCase()} · ${item.name} · ${item.status}`); option.value=item.id; return option; }));
  if (!job) { const option=node('option',`No ${state.mode} run selected`); option.value=''; $('history').prepend(option); }
  $('history').value = job?.id || '';
  $('artifacts').replaceChildren(...(job ? result.artifacts : []).map(name => {
    const button=node('button',name);
    button.addEventListener('click',()=>perform(async()=>{
      const blob=await api('artifact',{id:job.id,name},true), url=URL.createObjectURL(blob);
      const anchor=node('a'); anchor.href=url; anchor.download=name.split('/').at(-1); anchor.click();
      setTimeout(()=>URL.revokeObjectURL(url),1000);
    })); return button;
  }));
  renderReport();
}
async function refresh() {
  if (state.polling) return;
  state.polling = true;
  try {
    let result = await api('status', {id: state.selectedId});
    if (result.job?.mode !== state.mode) {
      const match = result.history.find(job => job.mode === state.mode);
      if (match) result = await api('status', {id: match.id});
    }
    state.data = result; state.connected = true;
    state.selectedId = result.job?.mode === state.mode ? result.job.id : '';
    $('updated').textContent = `${new Date().toLocaleTimeString()} · every ${state.refreshSeconds}s`;
    renderDashboard();
  } catch (error) { state.connected = false; notice(`Connection error: ${error.message}`, true); }
  finally { state.polling = false; updateUIState(); }
}
async function loadDataset() {
  state.dataset = null;
  state.dataset = await api('dataset',{path:$('dataset').value});
  $('dataset').value=state.dataset.path;
  if (!state.dataset.splits.includes(state.forms.eval.split)) {
    state.forms.eval.split=state.dataset.splits.find(s=>s==='val'||s==='test') || 'val';
    $('eval-split').value=state.forms.eval.split;
  }
  notice(`Dataset ready: ${state.dataset.names.length} classes · ${state.dataset.splits.join(', ')}`);
}
async function loadWeight() {
  state.weights[state.mode] = null;
  state.weights[state.mode] = await api('weight',{path:$('weights').value});
  $('weights').value=state.weights[state.mode].path;
  if (state.mode==='train' && state.forms.train.weight_mode!==2) {
    state.forms.train.weight_mode=3; $('train-weight_mode').value=3;
  }
  notice('Checkpoint selected. Model loading happens in the worker.');
}
async function applyOutput() {
  state.outputReady=false;
  const result=await api('output',{path:$('output').value});
  $('output').value=result.path; state.outputReady=true;
  $('path-hint').textContent=`${result.path}/${result.runs}/{train,eval,predict} · ${result.path}/${result.logs}/{train,eval,predict} — server paths`;
  notice('Output folders are ready.');
}
async function browse(path) {
  const data=await api('browse',{path,kind:state.browserTarget==='weights'?'weight':'folder'});
  state.browserData=data; $('browser-path').value=data.path;
  $('browser-up').disabled=data.parent===null;
  $('browser-select').hidden=state.browserTarget==='weights';
  $('browser-hint').textContent=data.truncated?'Showing the first 500 entries. Enter a narrower path.':'Folders and files on the execution computer.';
  $('browser-list').replaceChildren(...data.entries.map(entry=>{
    const button=node('button',`${entry.directory?'▸  ':'    '}${entry.name}`);
    button.addEventListener('click',()=>perform(async()=>{
      if (entry.directory) await browse(entry.path);
      else { $('weights').value=entry.path; await loadWeight(); $('browser').close(); }
    })); return button;
  }));
}
$('connect').addEventListener('click',()=>perform(async()=>{
  state.connected=false;
  const defaults=await api('defaults');
  for (const mode of ['train','eval']) createFields(mode, defaults);
  state.weights={train:null,eval:null}; state.dataset=null; $('weights').value='';
  $('output').value=defaults.output_root; state.outputReady=true;
  state.refreshSeconds=defaults.refresh_seconds;
  clearInterval(state.timer); state.timer=setInterval(refresh,state.refreshSeconds*1000);
  state.connected=true; await refresh(); notice('Connected. Select a dataset and configure a run.');
  if (state.connected) sessionStorage.setItem('trainer-token', $('token').value);
}));
$('refresh').addEventListener('click',()=>perform(refresh));
$('load-dataset').addEventListener('click',()=>perform(loadDataset));
$('load-weights').addEventListener('click',()=>perform(loadWeight));
$('apply-output').addEventListener('click',()=>perform(applyOutput));
$('dataset').addEventListener('input',()=>{ state.dataset=null; updateUIState(); });
$('weights').addEventListener('input',()=>{ state.weights[state.mode]=null; updateUIState(); });
$('output').addEventListener('input',()=>{ state.outputReady=false; updateUIState(); });
$('output').addEventListener('change',()=>perform(applyOutput));
for (const [id,action] of [['dataset',loadDataset],['weights',loadWeight],['output',applyOutput]]) {
  $(id).addEventListener('keydown',event=>{ if(event.key==='Enter'){event.preventDefault();perform(action);} });
}
for (const tab of document.querySelectorAll('[data-mode]')) tab.addEventListener('click',()=>{
  state.mode=tab.dataset.mode; state.selectedId=''; $('weights').value=state.weights[state.mode]?.path || '';
  updateUIState(); renderDashboard(); if(state.connected) refresh();
});
$('history').addEventListener('change',()=>{
  state.selectedId=$('history').value;
  const job=state.data.history.find(item=>item.id===state.selectedId);
  if(job){state.mode=job.mode; $('weights').value=state.weights[state.mode]?.path || '';}
  refresh();
});
$('run').addEventListener('click',()=>{
  for (const input of document.querySelectorAll(`#${state.mode}-fields input`)) {
    if (!input.reportValidity()) return;
  }
  perform(async()=>{
  const job=await api('start',{mode:state.mode, dataset_root:state.dataset.path,
    weights:state.weights[state.mode]?.path || '', output_root:$('output').value,settings:state.forms[state.mode]});
  state.selectedId=job.id; notice(`${job.mode.toUpperCase()} started: ${job.name}`); await refresh();
  });
});
$('stop').addEventListener('click',()=>perform(async()=>{await api('stop');notice('Stop requested. Waiting for the worker to exit.');await refresh();setTimeout(refresh,1500);}));
for(const button of document.querySelectorAll('[data-browse]')) button.addEventListener('click',()=>perform(async()=>{
  state.browserTarget=button.dataset.browse;
  $('browser-title').textContent=state.browserTarget==='weights'?'Select server checkpoint':'Select server folder';
  await browse('.'); $('browser').showModal();
}));
$('close-browser').addEventListener('click',()=>$('browser').close());
$('browser-up').addEventListener('click',()=>perform(()=>browse(state.browserData.parent)));
$('browser-go').addEventListener('click',()=>perform(()=>browse($('browser-path').value)));
$('browser-path').addEventListener('keydown',event=>{if(event.key==='Enter')perform(()=>browse($('browser-path').value));});
$('browser-select').addEventListener('click',()=>perform(async()=>{
  $(state.browserTarget).value=state.browserData.path;
  if(state.browserTarget==='dataset')await loadDataset(); else await applyOutput();
  $('browser').close();
}));
for(const id of ['curve','curve-class','normalized'])$(id).addEventListener('change',renderReport);
const initialToken=new URLSearchParams(location.hash.slice(1)).get('token') || sessionStorage.getItem('trainer-token');
if(initialToken){$('token').value=initialToken;history.replaceState(null,'',location.pathname);$('connect').click();}
updateUIState();renderDashboard();
