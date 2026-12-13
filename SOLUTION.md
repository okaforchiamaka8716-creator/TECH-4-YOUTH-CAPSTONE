# Instructor walkthrough

1. Start the vulnerable server and open Burp's built-in browser at http://127.0.0.1:8000.
2. Sign in as alex with AlexLab123!. Inspect POST /login in Proxy HTTP history: the server issues a session cookie and redirects to /verify (303).
3. Open the training mailbox, copy the generated code, and submit it. Observe the new session cookie and GET /dashboard. Sign out.
4. Sign in as jordan with JordanLab456!. Do not submit a verification code. The mailbox returns 403.
5. Send the target session's GET /verify request to Repeater. Change the request path to /dashboard, retaining the target's session cookie. Send it. Expected result: HTTP 200, Jordan's fictional balance and LAB SOLVED flag. No code is needed.
6. As a negative control, remove the Cookie header and resend. Expect 303 to /login.
7. Start the fixed server with `python3 app.py --fixed --port 8001`. Repeat using fresh cookies; expect 303 to /verify rather than private account data. Complete Alex's normal flow to ensure legitimate users still work.

## Root cause

The password step creates a server-side session with user identity and verified=False. The vulnerable dashboard checks session existence but not verified. The patch checks both. In production, enforce completed MFA centrally on every protected route, expire pending sessions and codes, limit retries, rotate session IDs, and use HTTPS and appropriate cookie settings. The teaching app intentionally omits production controls such as expiry and CSRF protection. All credentials and balances are synthetic.
