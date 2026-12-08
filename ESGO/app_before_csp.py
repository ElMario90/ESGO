import os, sqlite3, secrets
from flask import Flask, request, session, redirect, abort, render_template_string
from werkzeug.security import generate_password_hash, check_password_hash
app=Flask(__name__)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', PERMANENT_SESSION_LIFETIME=1800, MAX_CONTENT_LENGTH=16384)
app.secret_key=os.environ.get('SECRET_KEY') or secrets.token_hex(32)
DB=os.environ.get('DESK_DB','desk.db')
def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
with db() as c:
    c.executescript('CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT UNIQUE, password TEXT, role TEXT); CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, owner INTEGER, title TEXT, body TEXT);')
    for name,role in [('alice','user'),('bob','user'),('admin','admin')]:
        c.execute('INSERT OR IGNORE INTO users(name,password,role) VALUES(?,?,?)',(name,generate_password_hash(name+'-Demo-2026', method='pbkdf2:sha256:1000000'),role))
@app.before_request
def csrf_check():
    if request.method == 'POST' and (not session.get('csrf') or not secrets.compare_digest(session['csrf'],request.form.get('csrf',''))): abort(403)
    if request.method == 'POST' and request.path == '/create' or request.method == 'POST' and request.path.startswith('/ticket/') and request.form.get('action') != 'delete':
        if not 1 <= len(request.form.get('title','').strip()) <= 120 or not 1 <= len(request.form.get('body','').strip()) <= 2000: abort(400)
def page(body,**kw):
    session.setdefault('csrf',secrets.token_hex(32))
    import re
    body=re.sub(r'(<form[^>]*>)',r'\1<input type=hidden name=csrf value="{{csrf}}">',body)
    kw['csrf']=session['csrf']
    return render_template_string('<html><title>ESGO — Escritorio Seguro</title><style>body{font:18px system-ui;max-width:850px;margin:50px auto;background:#eef3f8}main{background:white;padding:30px;border-radius:12px}input,textarea,button{padding:10px;margin:5px}a{color:#12528a}</style><main><h1>ESGO — Escritorio Seguro</h1>'+body+'</main></html>',**kw)
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        with db() as c: u=c.execute('SELECT * FROM users WHERE name=?',(request.form.get('name'),)).fetchone()
        if u and check_password_hash(u['password'],request.form.get('password','')):
            session.clear(); session.permanent=True; session.update(uid=u['id'],role=u['role']); return redirect('/')
        return 'Invalid credentials',401
    return page('<form method=post><input name=name placeholder=Username required><input name=password type=password required><button>Login</button></form>')
@app.route('/logout',methods=['POST'])
def logout():
    session.clear(); return redirect('/login')
@app.route('/')
def index():
    if not session.get('uid'): return redirect('/login')
    with db() as c: rows=(c.execute('SELECT * FROM tickets') if session['role']=='admin' else c.execute('SELECT * FROM tickets WHERE owner=?',(session['uid'],))).fetchall()
    return page('<form action=/logout method=post><button>Logout</button></form><form action=/create method=post><input name=title required><textarea name=body required></textarea><button>Create ticket</button></form>{% for t in rows %}<p><a href="/ticket/{{t.id}}">{{t.title}}</a></p>{% endfor %}',rows=rows)
@app.route('/create',methods=['POST'])
def create():
    if not session.get('uid'): abort(401)
    with db() as c: c.execute('INSERT INTO tickets(owner,title,body) VALUES(?,?,?)',(session['uid'],request.form['title'],request.form['body']))
    return redirect('/')
@app.route('/ticket/<int:tid>',methods=['GET','POST'])
def ticket(tid):
    if not session.get('uid'): abort(401)
    with db() as c:
        t=c.execute('SELECT * FROM tickets WHERE id=?',(tid,)).fetchone()
        if not t: abort(404)
        if session['role'] != 'admin' and t['owner'] != session['uid']: abort(403)
        if request.method=='POST':
            if request.form.get('action')=='delete': c.execute('DELETE FROM tickets WHERE id=?',(tid,))
            else: c.execute('UPDATE tickets SET title=?,body=? WHERE id=?',(request.form['title'],request.form['body'],tid))
            return redirect('/')
    return page('<a href="/">Back</a><form method=post><input name=title value="{{t.title}}"><textarea name=body>{{t.body}}</textarea><button name=action value=edit>Save</button><button name=action value=delete>Delete</button></form>',t=t)

@app.after_request
def security_headers(response):
    response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'; base-uri 'self'; form-action 'self'"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response

if __name__=='__main__': app.run(host='127.0.0.1',port=5000)
