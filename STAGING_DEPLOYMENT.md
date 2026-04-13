# FinexPro Staging Deployment (No Docker)

This guide matches:

- Backend on InterServer VPS
- Frontend via DirectAdmin (static files)

## 1) Backend on VPS

### 1.1 Initial server setup

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nginx git
sudo mkdir -p /opt/finexpro
sudo chown -R $USER:$USER /opt/finexpro
```

### 1.2 Clone project and install backend

```bash
cd /opt/finexpro
git clone <YOUR_REPO_URL> backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 1.3 Configure backend environment

```bash
cp .env.vps.example .env
```

Then edit `.env` and set:

- `SECRET_KEY` (strong random value)
- `CORS_ORIGINS` to your frontend domain
- `DATABASE_URL` (SQLite for staging or PostgreSQL)

### 1.4 Configure systemd service

```bash
sudo cp deploy/vps/finexpro-backend.service.example /etc/systemd/system/finexpro-backend.service
sudo systemctl daemon-reload
sudo systemctl enable finexpro-backend
sudo systemctl start finexpro-backend
sudo systemctl status finexpro-backend --no-pager
```

### 1.5 Configure Nginx reverse proxy

```bash
sudo cp deploy/vps/finexpro-nginx.conf.example /etc/nginx/sites-available/finexpro-backend
sudo ln -s /etc/nginx/sites-available/finexpro-backend /etc/nginx/sites-enabled/finexpro-backend
sudo nginx -t
sudo systemctl reload nginx
```

Then add SSL (Let's Encrypt recommended) for your backend subdomain.

### 1.6 Verify backend

```bash
curl http://127.0.0.1:8000/health
curl https://api.your-domain.com/health
```

---

## 2) Frontend on DirectAdmin

### 2.1 Build locally or through GitHub Action

```bash
cd finexpro-frontend
npm ci
npm run build
```

### 2.2 Configure API URL for staging

Set `VITE_API_BASE_URL` to your backend API endpoint, for example:

- `https://api.your-domain.com/api/v1`

### 2.3 Upload build to DirectAdmin

Upload contents of `finexpro-frontend/dist` to your domain public directory (e.g. `public_html/`).

### 2.4 SPA rewrite rule

Ensure DirectAdmin/Apache or Nginx config rewrites unknown routes to `index.html`.

---

## 3) CI/CD Workflows

Available workflows:

- `CI`: tests backend + builds frontend + uploads artifacts
- `Deploy Backend VPS`: deploys backend over SSH to VPS
- `Deploy Frontend DirectAdmin`: builds frontend and uploads `dist` via FTP

Required GitHub Secrets:

- `VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY`
- `DA_FTP_HOST`, `DA_FTP_USER`, `DA_FTP_PASSWORD`, `DA_FTP_TARGET_DIR`
- `VITE_API_BASE_URL_STAGING`

---

## 4) Security Notes

- Never commit real `.env` files.
- Use unique `SECRET_KEY` per environment.
- Keep `CORS_ORIGINS` strict (no `*`).
- Prefer PostgreSQL + managed backups for production.
