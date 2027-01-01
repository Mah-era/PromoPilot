import os, webbrowser, threading
from app import app, root, save, generate

if __name__ == "__main__":
    if not root.exists():
        save(generate())
    port = int(os.getenv("PORT", 5080))
    if not os.getenv("NO_BROWSER"):
        threading.Timer(1, lambda: webbrowser.open(f"http://127.0.0.1:{port}")).start()
    app.run(host="127.0.0.1", port=port)
