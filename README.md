# Joyst Corporation — Web Control Panel (Free Hosting Guide)

## Free Hosting Options (Python 3.11 + Docker)
1. **Render.com (Free Web Service using Docker):**
   - Upload the `web_panel/` folder to a private GitHub repo.
   - On Render.com -> New -> Web Service -> Connect repo -> Runtime: **Docker**.
   - Set environment variable `PANEL_PIN` (e.g. `1234`) so only you can control the panel.
   *(Note: Render free tier sleeps after 15 min of inactivity; for 24/7 no-sleep, use Oracle Cloud Free Tier VPS.)*

2. **Any Linux / Oracle Cloud Free Tier VPS:**
   ```bash
   cd web_panel
   python3.11 -m pip install -r requirements.txt
   export PANEL_PIN="1234"
   python3.11 app.py
   ```
   Open `http://YOUR_SERVER_IP:8080` from any phone or PC browser.
