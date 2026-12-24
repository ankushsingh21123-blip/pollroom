PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PollRoom</title><style>
body{font-family:system-ui,sans-serif;max-width:640px;margin:24px auto;padding:0 14px;background:#f6f7fb;color:#1c1c28}
h1{margin:0 0 4px}.card{background:#fff;border-radius:12px;padding:14px;margin:12px 0;box-shadow:0 1px 4px #0001}
input{padding:8px;border:1px solid #ccd;border-radius:8px;width:100%;box-sizing:border-box;margin:3px 0}
button{padding:8px 12px;border:0;border-radius:8px;background:#5b4be0;color:#fff;cursor:pointer;margin:3px 0}
.bar{background:#e6e6f4;border-radius:6px;height:10px;margin:2px 0 8px}.bar i{display:block;height:10px;background:#5b4be0;border-radius:6px}
small{color:#667}#msg{color:#b00020;min-height:1.2em}.card{overflow-wrap:anywhere}input,select{max-width:100%;min-width:0}#sum,#list{overflow-x:auto}button:disabled{opacity:.6}
</style></head><body>
<h1>PollRoom</h1><small>Demo project, synthetic data. One vote per voter name.</small>
<form class="card" id="create"><b>New poll</b><input id="q" name="q" aria-label="Question" required placeholder="Question"><input id="o" name="o" aria-label="Options separated by commas" required placeholder="Options, comma separated">
<button id="mk">Create poll</button></form><div id="msg" role="status"></div><div id="list"></div>
<script>
const msg=t=>document.getElementById('msg').textContent=t||'';
async function api(u,m,b){const r=await fetch(u,{method:m||'GET',headers:{'Content-Type':'application/json'},body:b?JSON.stringify(b):undefined});
const j=await r.json();if(!r.ok)throw new Error(j.error);return j}
function esc(s){return s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
async function load(){const ps=await api('/api/polls');const l=document.getElementById('list');l.innerHTML='';
ps.forEach(p=>{const d=document.createElement('div');d.className='card';
d.innerHTML='<b>'+esc(p.question)+'</b> <small>('+p.total+' votes)</small><br>'+p.options.map(o=>
'<div><label>'+esc(o.label)+' <small>'+o.votes+' / '+o.percent+'%</small></label><div class="bar"><i style="width:'+o.percent+'%"></i></div>'+
'<button aria-label="Vote for '+esc(o.label)+'" data-p="'+p.id+'" data-o="'+o.id+'">Vote</button></div>').join('')+
'<input placeholder="Your name" id="v'+p.id+'"><button data-del="'+p.id+'" style="background:#888">Delete poll</button>';l.appendChild(d)})}
document.getElementById('create').addEventListener('submit', async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const button = document.getElementById('mk');
  if (button.disabled) return;
  const values = () => Object.fromEntries(new FormData(form));
  const draft = values();
  button.disabled = true;
  msg();
  try {
    await api('/api/polls', 'POST', {question: draft.q, options: draft.o.split(',')});
    if (JSON.stringify(values()) === JSON.stringify(draft)) form.reset();
    try { await load(); }
    catch { msg('Saved. Refresh to load the latest list.'); }
  } catch (error) {
    msg(error.message);
  } finally {
    button.disabled = false;
  }
});
document.getElementById('list').onclick=async e=>{const t=e.target;try{msg();
if(t.dataset.o){await api('/api/polls/'+t.dataset.p+'/vote','POST',{voter:document.getElementById('v'+t.dataset.p).value,option_id:+t.dataset.o});load()}
if(t.dataset.del){await api('/api/polls/'+t.dataset.del,'DELETE');load()}}catch(x){msg(x.message)}};
load().catch(error => msg(error.message));</script></body></html>"""
