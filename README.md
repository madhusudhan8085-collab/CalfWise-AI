# CalfWise AI (CowCare AI)

An intelligent calf care and dairy herd management system featuring **AI cow health photo screening**, **smart milk requirement calculations**, **automatic age tracking**, **calf weight & growth monitoring**, **daily feeding management**, **health records**, and **automated reminders**. Designed for farmers with a clean, responsive experience across desktop, laptop, tablet, and mobile devices.

---

## Key Features

- **AI Cow Health Screening**: Upload or capture a photo of a cow to screen for visible signs of *Lumpy Skin Disease*, *Foot-and-Mouth Disease*, or *Healthy* status using a PyTorch MobileNetV3-Small model (`/predict`).
- **Calf Registration & Profile Management**: Register calves with ear tag, date of birth, gender, breed, birth weight, mother's ID/name, and notes.
- **Automatic Age Tracking**: Automatically calculates and displays calf age in days, weeks, and months from date of birth.
- **Smart Milk Requirement Calculator**: Calculates age- and weight-appropriate daily milk volume (~10% body weight rule with colostrum and step-down weaning stages), number of feeding sessions, quantity per session, feeding schedule, and veterinary guidance notice.
- **Weight & Growth Monitoring**: Record calf weights over time, track total gain and Average Daily Gain (ADG), and view an interactive growth chart comparing actual weights against an age-specific dairy calf reference curve.
- **Feeding Management**: Plan and log Morning, Afternoon, and Evening milk sessions with planned vs. actual liters fed.
- **Automatic Reminders**: Track Feeding, Weight, Vaccination, Deworming, and Health Checkup reminders (completed only on explicit user action).
- **Calf Health Records**: Log observations, symptoms, vaccinations, medications, and veterinary visits with non-diagnostic safety disclaimers.
- **Farmer Authentication & Data Isolation**: Secure `scrypt` password hashing, HMAC-SHA256 bearer tokens, and SQLite persistence with idempotent migrations.
- **Bilingual & Responsive UI**: Light/Dark theme toggle, English / ಕನ್ನಡ (Kannada) language switcher, collapsible mobile navigation drawer, and verified layouts from `360px` mobile to `1920px` desktop.

---

## Technology Stack

- **Backend**: Python 3.13, FastAPI, Uvicorn, Pydantic, SQLite (`sqlite3` with WAL mode & versioned migrations)
- **AI / ML**: PyTorch, TorchVision (`MobileNetV3-Small`), Pillow
- **Frontend**: Vanilla HTML5, CSS3 (CSS Variables, Grid/Flexbox), ES6 JavaScript, inline SVG growth charts
- **Testing**: `pytest`, `httpx`, `fastapi.testclient`

---

## Installation & Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/madhusudhan8085-collab/CalfWise-AI.git
   cd CalfWise-AI
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r backend/requirements.txt
   ```

3. **Run the application**
   ```bash
   python -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000
   ```

4. **Open in browser**
   Visit `http://127.0.0.1:8000`

5. **Run automated tests**
   ```bash
   pip install pytest httpx
   python -m pytest -v backend/tests/test_cowcare.py
   ```

---

## Screenshots

> Add screenshots of the Dashboard, Calf Growth Chart, Smart Milk Calculator, and Mobile Drawer here after deployment or capture:
> - `docs/screenshots/dashboard-desktop.png`
> - `docs/screenshots/milk-calculator.png`
> - `docs/screenshots/calf-growth-chart.png`
> - `docs/screenshots/mobile-responsive.png`

---

## Suggested GitHub Topics

`calf-care` `dairy-farming` `agritech` `fastapi` `pytorch` `sqlite` `responsive-web-app` `livestock-management`

---

## Disclaimer

AI screening results, milk feeding calculations, and health logs are farm management and screening aids only and do **not** replace professional veterinary diagnosis or treatment.
