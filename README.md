# NovaBank | Authentication training lab

Apprentice • Python 3.9+ • No external dependencies

A fictional banking portal inspired by [PortSwigger's 2FA simple bypass lab](https://portswigger.net/web-security/authentication/multi-factor/lab-2fa-simple-bypass). This is an independent teaching application, not PortSwigger code.

## Run locally

Download and extract the ZIP, then open a terminal in `novabank-lab`:

```sh
python3 app.py
```

On Windows use `py -3 app.py` instead. Visit http://127.0.0.1:8000. If port 8000 is busy, use `python3 app.py --port 8001` and adjust the URL. Stop with Ctrl+C. Restarting clears all sessions. No database, Docker, or pip installation required.

## Git cloning

This package is ready to commit to your own Git repository. No remote repository has been published. After extracting, initialize and commit:

```sh
 git init
 git add .
 git commit -m "Add NovaBank authentication lab"
 git branch -M main
```

Create an empty repository on your Git hosting service, then run:

```sh
 git remote add origin YOUR_REPOSITORY_URL
 git push -u origin main
```

Students can then run `git clone YOUR_REPOSITORY_URL`, enter the cloned directory and start `python3 app.py`.

## Student challenge

NovaBank requires a password and a security code. You have your own account and the password for a fictional target account, but not its mailbox. Access the target dashboard without completing the security code step. Capture the lab flag and document your findings.

| Account | Username | Password | Mailbox |
|---|---|---|---|
| Your account | alex | AlexLab123! | Available |
| Target account | jordan | JordanLab456! | Unavailable |

Use Burp Suite > Proxy > Open browser. Visit the local URL, keep interception off while browsing, and inspect HTTP history. Investigate the normal login flow with your own account first. Record session and redirect behavior. Then investigate the target account. The flag appears only when the target dashboard is accessed without completing verification.

## Deliverables

- Screenshots of normal login and the target's verification screen.
- Redacted HTTP evidence of the vulnerability, including response status.
- Flag and explanation of the authentication state mistake.
- Business impact and recommended server-side fix.
- Retest evidence against the corrected version.

For a corrected comparison, stop the application and start `python3 app.py --fixed` (or use a separate port). Log in again; old sessions will not carry over.

## Instructor resources

`SOLUTION.md` contains the walkthrough and remediation explanation. Remove that file before distributing if you want a blind challenge. Source code is visible to students; ask them to use black-box testing first.

Run `python3 -m unittest -v test_app` to verify both modes. The server is deliberately restricted to loopback. Do not deploy this training application to a public server. It is not production banking software.
