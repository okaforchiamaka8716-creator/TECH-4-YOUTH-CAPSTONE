import threading
import unittest
import http.client
from urllib.parse import urlencode
from http.server import ThreadingHTTPServer
import app

class LabTests(unittest.TestCase):
    def setUp(self):
        app.SESSIONS.clear(); app.FIXED = False
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), app.Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True); self.thread.start()
    def tearDown(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join()
    def req(self, method, path, fields=None, cookie=None):
        conn = http.client.HTTPConnection('127.0.0.1', self.server.server_port)
        headers = {'Content-Type':'application/x-www-form-urlencoded'}
        if cookie: headers['Cookie'] = cookie
        conn.request(method, path, urlencode(fields) if fields is not None else None, headers)
        r = conn.getresponse(); result = (r.status, dict(r.getheaders()), r.read().decode()); conn.close(); return result
    def login(self, user, password):
        status, headers, _ = self.req('POST','/login',{'username':user,'password':password})
        self.assertEqual(status,303); self.assertEqual(headers['Location'],'/verify'); return headers['Set-Cookie'].split(';')[0]
    def test_vulnerable(self):
        self.assertEqual(self.req('GET','/dashboard')[0],303)
        cookie = self.login('jordan','JordanLab456!')
        self.assertEqual(self.req('GET','/mailbox',cookie=cookie)[0],403)
        status, _, body = self.req('GET','/dashboard',cookie=cookie)
        self.assertEqual(status,200); self.assertIn('LAB SOLVED',body)
        self.req('POST','/logout',cookie=cookie)
        self.assertEqual(self.req('GET','/dashboard',cookie=cookie)[0],303)
    def test_fixed(self):
        app.FIXED = True
        cookie = self.login('jordan','JordanLab456!')
        status, headers, body = self.req('GET','/dashboard',cookie=cookie)
        self.assertEqual(status,303); self.assertEqual(headers['Location'],'/verify'); self.assertNotIn('LAB SOLVED',body)
        cookie = self.login('alex','AlexLab123!')
        code = app.SESSIONS[cookie.split('=',1)[1]]['code']
        self.assertEqual(self.req('GET','/mailbox',cookie=cookie)[0],200)
        self.assertEqual(self.req('POST','/verify',{'code':'bad'},cookie)[0],400)
        status, headers, _ = self.req('POST','/verify',{'code':code},cookie)
        self.assertEqual(status,303)
        new = headers['Set-Cookie'].split(';')[0]
        self.assertEqual(self.req('GET','/dashboard',cookie=new)[0],200)
        self.assertEqual(self.req('GET','/dashboard',cookie=cookie)[0],303)
    def test_wrong_password(self):
        self.assertEqual(self.req('POST','/login',{'username':'alex','password':'bad'})[0],401)

if __name__ == '__main__': unittest.main()
