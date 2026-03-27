from flask import Flask, render_template
from flask_socketio import SocketIO

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

cart_data = []

@socketio.on("cart_update")
def handle_cart_update(data):
    global cart_data
    cart_data = data
    socketio.emit("update_cart", cart_data)  # Broadcast updated cart to all clients

if __name__ == "__main__":
    socketio.run(app, debug=True)
