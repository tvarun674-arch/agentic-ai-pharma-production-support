import os,json,sqlite3
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from support import Support
def handler(s):
    class H(BaseHTTPRequestHandler):
        def reply(self,n,d,kind="application/json"):
            self.send_response(n);self.send_header("Content-Type",kind);self.end_headers();self.wfile.write((json.dumps(d) if kind=="application/json" else d).encode())
        def do_GET(self):
            if self.path=="/": return self.reply(200,PAGE,"text/html; charset=utf-8")
            if self.path=="/report": return self.reply(200,s.report())
            self.reply(404,{"error":"Unknown endpoint"})
        def do_POST(self):
            routes={"/create":s.create,"/analyze":s.analyze,"/decide":s.decide}
            try:
                if self.path not in routes: return self.reply(404,{"error":"Unknown endpoint"})
                n=int(self.headers.get("Content-Length","0"))
                if not 0<n<=100000: raise ValueError("Invalid size")
                self.reply(200,routes[self.path](**json.loads(self.rfile.read(n))))
            except (ValueError,TypeError,sqlite3.Error): self.reply(400,{"error":"Invalid request or state"})
            except Exception: self.reply(502,{"error":"Model or service unavailable; check server configuration"})
    return H
PAGE="""<!doctype html><meta charset=utf-8><title>AI Support</title><style>body{font:16px system-ui;background:#edf2f7;color:#18334c;max-width:1000px;margin:30px auto;padding:20px}section{background:white;padding:20px;margin:15px 0;border-radius:8px}textarea{width:95%;height:130px}button,select{padding:10px;margin:6px}pre{white-space:pre-wrap;overflow-wrap:anywhere}td,th{padding:8px;text-align:left}</style><h1>AI Production Support</h1><p>Synthetic logs only. Recommendations never execute changes.</p><section><h2>Incident queue</h2><p id=stats></p><table><thead><tr><th>ID</th><th>Title</th><th>Priority</th><th>State</th><th>SLA deadline</th></tr></thead><tbody id=rows></tbody></table><button onclick="load()">Refresh</button></section><section><h2>Operations</h2><select id=op><option>create</option><option>analyze</option><option>decide</option></select><textarea id=data></textarea><button onclick="run()">Submit</button><pre id=out></pre></section><section><h2>Investigation and audit evidence</h2><pre id=details></pre></section><script>const e=x=>document.getElementById(x),samples={create:{title:'API timeout',logs:['Synthetic API timeout error']},analyze:{id:1},decide:{id:1,actor:'reviewer',approved:true,reason:'Reviewed evidence'}};function sample(){e('data').value=JSON.stringify(samples[e('op').value],null,2)}e('op').onchange=sample;sample();async function api(p,d){const r=await fetch(p,d===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});const j=await r.json();if(!r.ok)throw Error(j.error);return j}async function load(){try{const r=await api('/report');e('stats').textContent=r.incidents.length+' incidents | '+r.incidents.filter(x=>x.sla_due).length+' overdue';e('rows').replaceChildren();for(const x of r.incidents){const tr=document.createElement('tr');for(const y of [x.id,x.title,x.priority,x.state,x.due]){const td=document.createElement('td');td.textContent=y;tr.append(td)}e('rows').append(tr)}e('details').textContent=JSON.stringify(r,null,2)}catch(x){e('out').textContent=x.message}}async function run(){e('out').textContent='Processing';try{e('out').textContent=JSON.stringify(await api('/'+e('op').value,JSON.parse(e('data').value)),null,2);await load()}catch(x){e('out').textContent=x.message}}load()</script>"""
if __name__=="__main__":
    ThreadingHTTPServer((os.environ.get("HOST","127.0.0.1"),int(os.environ.get("PORT","8000"))),handler(Support(os.environ.get("APP_DB","support.db")))).serve_forever()
