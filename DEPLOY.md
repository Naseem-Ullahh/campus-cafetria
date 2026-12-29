# Putting it online

Two ways, depending on what you need:

| | A. Demo link | B. Real deployment |
|---|---|---|
| What | A temporary public link to the app running on **your laptop** | The app and database run **in the cloud** |
| Laptop must be on | Yes | No |
| Address | `https://random-words.trycloudflare.com` (new each time) | `https://signals-cafe.onrender.com` (fixed) |
| Cost | Free | Free to start (Aiven + Render); about $12/month to never sleep |
| Time | 10 minutes | About an hour the first time |

Get the app working on your computer first ([SETUP.md](SETUP.md)).

---

## Before anyone else can reach it (both ways)

1. **Change the staff passwords.** The demo ones are printed in the README on GitHub, so anyone
   with your link could sign in as the manager. For each staff account:
   ```bash
   server/.venv/bin/python server/set_password.py EMP-0001     # then EMP-0002, EMP-0003
   ```
   (Windows: `server\.venv\Scripts\python server\set_password.py EMP-0001`)
2. **Debug mode off:** in `server/.env`, `DEBUG=0` (the default). Debug mode shows code and error
   details to whoever is looking, so it must never be on while the site is reachable from outside.

Running `init_db.py --reset` or the test suite puts the demo passwords back, so do step 1 again
after either.

---

## A. Demo link (Cloudflare quick tunnel)

A free tool, `cloudflared`, gives the app on your laptop a public https address. No account needed.

**1. Install cloudflared** (once)

- Ubuntu / Debian:
  ```bash
  curl -L -o cloudflared.deb https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
  sudo dpkg -i cloudflared.deb
  ```
- Windows: `winget install --id Cloudflare.cloudflared` (then open a new terminal)

**2. Start the app** as usual (MySQL running, then `server/.venv/bin/python server/app.py`).

**3. In a second terminal**, start the tunnel:
```bash
cloudflared tunnel --url http://127.0.0.1:5000
```
After a few seconds it prints a box with a link like
`https://able-river-cats-maple.trycloudflare.com`. Share that link - it works on phones too.

**4. To stop**, press Ctrl+C in the tunnel terminal. The link stops working; you get a new one
next time.

Notes: the link only works while your laptop, MySQL, the app and the tunnel are all running.
Quick tunnels are meant for testing and demos, not for real use.

---

## B. Real deployment (Aiven MySQL + Render)

```
students / staff  ──https──▶  Render (Flask + gunicorn)  ──encrypted──▶  Aiven (MySQL)
                               builds from your GitHub main
```

### B1. Create the database on Aiven

1. Sign up at **aiven.io** (free plan, no card) and create a service: **MySQL**, **Free plan**,
   any region close to Pakistan.
2. Wait until it says **Running** (a few minutes).
3. **Allow triggers:** the app's rules live in database triggers and procedures, and a hosted
   database user may only create those when the setting `log_bin_trust_function_creators` is on.
   In the service go to **Service settings → Advanced configuration → Add configuration options**,
   pick `mysql.log_bin_trust_function_creators`, set it to **on** and save. *(Menu names may differ
   a little - search the advanced settings for `log_bin_trust_function_creators`. If your plan
   doesn't offer it, see "If Aiven won't take the database" below.)*
4. On the service **Overview**, note the **Host**, **Port**, **User** (`avnadmin`) and
   **Password**, and download the **CA certificate** (`ca.pem`). Save it in the project as
   `server/ca.pem` - `.pem` files are in `.gitignore`, so it won't be uploaded.

### B2. Load the database from your laptop

Point the install script at Aiven for one command, using environment variables (they win over
`server/.env`, so your local settings stay as they are):

```bash
export DB_HOST=your-service.aivencloud.com DB_PORT=12345 DB_USER=avnadmin \
       DB_PASSWORD='the Aiven password' DB_SSL_CA=server/ca.pem
server/.venv/bin/python server/init_db.py
server/.venv/bin/python server/set_password.py EMP-0001      # and EMP-0002, EMP-0003
unset DB_HOST DB_PORT DB_USER DB_PASSWORD DB_SSL_CA
```
```powershell
# Windows PowerShell
$env:DB_HOST="your-service.aivencloud.com"; $env:DB_PORT="12345"; $env:DB_USER="avnadmin"
$env:DB_PASSWORD="the Aiven password"; $env:DB_SSL_CA="server\ca.pem"
server\.venv\Scripts\python server\init_db.py
server\.venv\Scripts\python server\set_password.py EMP-0001
```

`Database campus_cafeteria is ready.` means it worked. The demo customers (STU001 ...) are
created too; they're handy for showing the app and harmless to keep for a trial.

### B3. Run the app on Render

1. Sign up at **render.com** with your GitHub account and allow it to see the
   `campus-cafetria` repository.
2. **New → Blueprint**, choose the repository. Render reads `render.yaml` from the project and
   asks for the four database values: `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD` (from B1).
3. After it's created, open the service → **Environment → Secret Files → Add Secret File**:
   filename `ca.pem`, contents = paste the whole `ca.pem` file. Save.
4. **Manual Deploy → Deploy latest commit**. When the log shows `Booting worker` and the status
   is **Live**, open the `https://....onrender.com` address at the top.

`render.yaml` already sets the rest: gunicorn as the server, `SECURE_COOKIES=1` (login only over
https), a random `SECRET_KEY`, and the certificate path.

### B4. Updating the live site

- **Code changes:** push to `main` on GitHub - Render rebuilds and goes live by itself in a few
  minutes.
- **Database changes** (new tables, procedures...): **never** run `init_db.py --reset` on the live
  database - it deletes every order, bill and account. Changes to a database with real data need
  a careful migration script; ask before doing it.

### Free plan limits

- Render's free service **sleeps after about 15 minutes** without visitors. The next visit wakes it
  (30-60 seconds), then it's normal. Open it a minute before a demo. The paid plan (~$7/month)
  never sleeps.
- Aiven's free MySQL is small (1 GB - plenty for this app) and has no guarantee. Check in its
  console whether **backups** are included before keeping real data there.

### If Aiven won't take the database

If `init_db.py` stops with *"This MySQL user may not create triggers"* and Aiven doesn't let you
turn on `log_bin_trust_function_creators`, use a MySQL host that gives you full (root) access to
your database, for example **Railway** (MySQL template, about $5/month of usage) or a small
virtual server. Everything else stays the same: put its host, port, user and password into Render
(and leave `DB_SSL_CA` empty if it doesn't use a certificate).

---

## Before real customers use it

The demo is fine as it is. Before the cafeteria relies on it day to day:

- [ ] Staff passwords changed (above), and demo customers removed or their passwords changed
- [ ] Backups of the database turned on and tested
- [ ] A paid Render plan, so the first customer of the day doesn't wait for it to wake up
- [ ] Still missing in the app: a limit on login attempts, a screen to create staff accounts, and
      "forgot password" (today the manager resets passwords with `set_password.py`)
- [ ] The billing rules confirmed by the cafeteria manager (due day, limits - all are settings on
      the **Amount receivable** page)
