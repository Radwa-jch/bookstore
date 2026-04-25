# Book Store App

Simple book-store demo: search books, view details and manage a cart.

Project structure

- `backend/` — Python Flask backend (API + SQLite DB)
- `frontend/` — Static frontend (HTML, CSS, JavaScript)

Prerequisites

- Python 3.8+ (or your system Python)

Backend (run API)

1. Open a terminal where you downloaded the project, and change into the backend folder:

   ```powershell
   cd "backend"
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Start the backend server:

   ```powershell
   python app.py
   ```

   The server runs by default on `http://127.0.0.1:5000`

Frontend (run UI)

1. Update the backend base URL used by the frontend. Open `frontend/js/api.js` and set the `BASE` variable to the backend address. For a local backend running with the default settings, set:

   ```js
   const BASE = "http://127.0.0.1:5000";
   ```

2. Serve the `frontend/` folder using a simple web server (do not open files as `file://`):

   ```powershell
   cd "frontend"
   python -m http.server 8000
   ```

3. Open the frontend in your browser:

   - http://127.0.0.1:8000/index.html

Alternative: VS Code Live Server

- Install the `Live Server` extension in Visual Studio Code.
- Open the `frontend/` folder in VS Code. Open `index.html`, then either click the `Go Live` button in the status bar or right-click the file and choose `Open with Live Server`.
- Live Server commonly serves files on `http://127.0.0.1:5500` (or another port shown by the extension). Use that URL to open the app in your browser (for example `http://127.0.0.1:5500/index.html`).
- Make sure `frontend/js/api.js` has the correct `BASE` value (e.g. `http://127.0.0.1:5000`) before testing so frontend requests go to the running backend.
