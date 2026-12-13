"""NovaBank: deliberately vulnerable, loopback-only teaching application."""
import argparse
import html
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import parse_qs, urlsplit

USERS = {'alex': ('AlexLab123!', 'Alex Morgan', '125,000', 'NB-1001'),
         'jordan': ('JordanLab456!', 'Jordan Lee', '840,000', 'NB-2002')}
SESSIONS = {}
FIXED = False

def esc(value):
    return html.escape(str(value), quote=True)

class Handler(BaseHTTPRequestHandler):
    def session(self):
        try:
            cookie = SimpleCookie(self.headers.get('Cookie', ''))
            token = cookie['sid'].value if 'sid' in cookie else ''
        except Exception:
            token = ''
        return token, SESSIONS.get(token)

    def page(self, title, body, status=200):
        content = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | NovaBank</title><style>
        *{{box-sizing:border-box}}body{{margin:0;background:#eef3f7;color:#142b40;font:16px system-ui,sans-serif}}header{{background:#102d43;color:white;padding:20px 7%;display:flex;justify-content:space-between;align-items:center}}header a{{color:#fff;margin-left:18px}}main{{max-width:720px;margin:48px auto;padding:32px;background:white;border-radius:16px;box-shadow:0 8px 30px #102d4312}}h1{{margin-top:0}}label{{display:block;margin:16px 0 6px}}input{{width:100%;padding:12px;border:1px solid #aab9c7;border-radius:6px}}button,.button{{display:inline-block;background:#14675e;color:white;border:0;border-radius:6px;padding:12px 22px;margin-top:20px;text-decoration:none;font:inherit;cursor:pointer}}a{{color:#14675e}}.note{{background:#edf5f5;padding:14px;border-radius:8px}}.error{{color:#a32222}}.solved{{background:#d9f7e4;padding:16px;border-radius:8px;color:#14532d}}.balance{{font-size:34px;font-weight:700}}footer{{text-align:center;color:#526578;font-size:13px;margin:30px}}@media(max-width:760px){{main{{margin:20px}}header{{flex-wrap:wrap}}}}</style><header><strong>NovaBank / Training</strong><nav><a href="/">Home</a><a href="/login">Sign in</a><a href="/dashboard">Account</a></nav></header><main>{body}</main><footer>Fictional banking portal • Local security training only</footer></html>'''.encode()
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(content)))
        self.end_headers(); self.wfile.write(content)

    def redirect(self, path, cookie=None):
        self.send_response(303); self.send_header('Location', path)
        if cookie is not None: self.send_header('Set-Cookie', cookie)
        self.send_header('Cache-Control', 'no-store'); self.send_header('Content-Length', '0'); self.end_headers()

    def login(self, error=''):
        self.page('Sign in', f'<h1>Welcome back</h1><p>Sign in to manage your account.</p><p class="error">{esc(error)}</p><form method="post" action="/login"><label for="u">Username</label><input id="u" name="username" required><label for="p">Password</label><input id="p" type="password" name="password" required><button>Continue</button></form>', 401 if error else 200)

    def verify(self, error=''):
        self.page('Verification', f'<h1>Security verification</h1><p>Enter the six-digit code sent to your registered mailbox.</p><p class="error">{esc(error)}</p><form method="post" action="/verify"><label for="c">Verification code</label><input id="c" name="code" inputmode="numeric" pattern="[0-9]{{6}}" required><button>Verify</button></form><p><a href="/mailbox">Open training mailbox</a></p><form method="post" action="/logout"><button>Cancel sign-in</button></form>', 400 if error else 200)

    def do_GET(self):
        path = urlsplit(self.path).path
        token, session = self.session()
        if path == '/':
            self.page('Home', '<h1>Banking made simple.</h1><p>Access your balances and account information with two-step verification.</p><a class="button" href="/login">Sign in to NovaBank</a><p class="note">Training environment. All accounts and balances are fictional.</p>')
        elif path == '/login': self.login()
        elif path == '/verify':
            if not session: return self.redirect('/login')
            if session['verified']: return self.redirect('/dashboard')
            self.verify()
        elif path == '/mailbox':
            if not session: return self.redirect('/login')
            if session['user'] != 'alex': return self.page('Mailbox', '<h1>Mailbox unavailable</h1><p>You do not have access to this mailbox.</p><a href="/verify">Return</a>', 403)
            self.page('Mailbox', f'<h1>Training mailbox</h1><p>NovaBank verification code:</p><h2>{esc(session["code"])}</h2><a href="/verify">Return to verification</a>')
        elif path == '/dashboard':
            if not session: return self.redirect('/login')
            # Intentional flaw: in vulnerable mode, only password-stage identity is checked.
            if FIXED and not session['verified']: return self.redirect('/verify')
            user = session['user']; _, name, balance, number = USERS[user]
            solved = user == 'jordan' and not session['verified']
            banner = '<div class="solved"><strong>LAB SOLVED</strong><p>Flag: NOVA{second_factor_skipped}</p></div>' if solved else ''
            self.page('Account', f'{banner}<h1>Hello, {esc(name)}</h1><p>Account: {esc(number)}</p><p>Available balance</p><div class="balance">NGN {esc(balance)}</div><p class="note">Recent transaction: Training account deposit</p><form method="post" action="/logout"><button>Sign out</button></form>')
        else: self.page('Not found', '<h1>Page not found</h1>', 404)

    def do_POST(self):
        path = urlsplit(self.path).path
        try: length = int(self.headers.get('Content-Length', '0'))
        except ValueError: return self.send_error(400)
        if not 0 <= length <= 8192: return self.send_error(413)
        data = parse_qs(self.rfile.read(length).decode('utf-8', errors='replace'))
        get = lambda key: data.get(key, [''])[0]
        token, session = self.session()
        if path == '/login':
            user = get('username'); entry = USERS.get(user)
            if not entry or not secrets.compare_digest(entry[0].encode(), get('password').encode()): return self.login('Invalid credentials.')
            SESSIONS.pop(token, None)
            token = secrets.token_urlsafe(32)
            SESSIONS[token] = {'user':user, 'verified':False, 'code':f'{secrets.randbelow(1000000):06d}'}
            self.redirect('/verify', f'sid={token}; Path=/; HttpOnly; SameSite=Lax')
        elif path == '/verify':
            if not session: return self.redirect('/login')
            if session['verified']: return self.redirect('/dashboard')
            if not secrets.compare_digest(get('code').encode(), session['code'].encode()): return self.verify('Invalid verification code.')
            session['verified'] = True
            SESSIONS.pop(token, None); token = secrets.token_urlsafe(32); SESSIONS[token] = session
            self.redirect('/dashboard', f'sid={token}; Path=/; HttpOnly; SameSite=Lax')
        elif path == '/logout':
            SESSIONS.pop(token, None); self.redirect('/login', 'sid=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0')
        else: self.send_error(404)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--fixed', action='store_true', help='Enable corrected dashboard access check')
    args = parser.parse_args(); FIXED = args.fixed
    server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    print(f'NovaBank: http://127.0.0.1:{args.port} ({"fixed" if FIXED else "vulnerable"})', flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
