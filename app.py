import eventlet
eventlet.monkey_patch()  # <--- ВАЖНО, должно быть до импорта Flask и SocketIO

from flask import Flask, jsonify, request
from flask_socketio import SocketIO
from flask_cors import CORS
import threading

app = Flask(__name__)
CORS(app)  # для разрешения CORS-запросов с фронтенда

# Разрешаем подключения с любых origin (Netlify будет с другого домена)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="eventlet")

# Общий счётчик (в памяти)
count = 0
count_lock = threading.Lock()


@app.route("/")
def index():
    return "Clicker server is running."

@app.route("/count")
def get_count():
    # Простой HTTP API для получения текущего значения (используется при первичной загрузке)
    global count
    return jsonify({"count": count})

@socketio.on("connect")
def on_connect():
    # при подключении отправляем текущее значение
    global count
    with count_lock:
        socketio.emit("update", {"count": count})

@socketio.on("click")
def on_click(data):
    # обработка клика от клиента
    # data может быть пустым или содержать дополнительные поля (не обязательно)
    global count
    with count_lock:
        count += 1
        new_val = count
    # рассылаем всем обновление
    socketio.emit("update", {"count": new_val}, broadcast=True)

if __name__ == "__main__":
    # Для локальной отладки (не нужен на Render, там используем gunicorn)
    socketio.run(app, host="0.0.0.0", port=5000)
