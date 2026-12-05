from flask import Flask, render_template_string, request

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>HediFi</title>
<style>body{font-family:sans-serif;text-align:center;padding:50px;background:#111;color:#fff;} input,button{padding:15px;font-size:18px;margin:10px;border-radius:10px;border:none;} button{background:#1DB954;color:white;font-weight:bold;}</style>
</head>
<body>
<h1>🎵 HediFi</h1>
<form method="POST">
<input type="text" name="query" placeholder="Название трека" required>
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

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8080)
