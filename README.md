# IA5 - Final Web App (Optimized & Render-ready)

**Slogan:** IA5 – Quantum Trading Intelligence  
**WhatsApp:** +57 316 304 4110

## Quick start (local)
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
# Open http://127.0.0.1:5000
```

## Deploy to Render
1. Push this repo to GitHub.
2. In Render: New → Web Service → Connect repo `ia5-webapp` → Deploy.
3. In Render dashboard set env vars: SITE_SLOGAN, WHATSAPP_LINK, SECRET_KEY
