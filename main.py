import threading
import time
from flask import Flask, render_template_string, request

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HediFi</title>
    <style>
        body { font-family: sans-serif; text-align: center; padding: 50px 20px; background: #111; color: #fff; }
        input { padding: 12px; font-size: 16px; border-radius: 8px; border: none; width: 70%; max-width: 300px; }
        button { padding: 12px 20px; font-size: 16px; border-radius: 8px; border: none; background: #1db954; color: #fff; font-weight: bold; margin-top: 10px; }
    </style>
</head>
<body>
    <h1>🎵 HediFi</h1>
    <form method="POST">
        <input type="text" name="query" placeholder="Название трека" required>
        <br>
        <button type="submit">Играть</button>
    </form>
    {% if message %}<p>{{ message }}</p>{% endif %}
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    message = ""
    if request.method == 'POST':
        query = request.form['query']
        message = f"Ищем: {query}..."
    return render_template_string(HTML, message=message)

def run_flask():
    app.run(host='127.0.0.1', port=8080, use_reloader=False)

if __name__ == '__main__':
    # Запускаем Flask в отдельном фоновом потоке
    threading.Thread(target=run_flask, daemon=True).start()
    time.sleep(1)

    # Проверяем, запущено ли на Android, и открываем встроенный браузер (WebView)
    try:
        from jnius import autoclass
        from android.runnable import run_on_ui_thread

        WebView = autoclass('android.webkit.WebView')
        WebViewClient = autoclass('android.webkit.WebViewClient')
        PythonActivity = autoclass('org.kivy.android.PythonActivity')

        @run_on_ui_thread
        def create_webview():
            activity = PythonActivity.mActivity
            webview = WebView(activity)
            settings = webview.getSettings()
            settings.setJavaScriptEnabled(True)
            settings.setDomStorageEnabled(True)
            webview.setWebViewClient(WebViewClient())
            activity.setContentView(webview)
            webview.loadUrl('http://127.0.0.1:8080')

        create_webview()

        # Держим главный поток активным
        while True:
            time.sleep(1)
    except ImportError:
        # Если запущено на ПК для теста
        while True:
            time.sleep(1)
            
