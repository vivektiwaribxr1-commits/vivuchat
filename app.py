import os
from flask import Flask, render_template
from flask_socketio import SocketIO, emit
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_key_123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///chat.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Database Model
class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False)
    content = db.Column(db.String(500), nullable=False)

# Initialize database
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

# When a user connects, send them all past messages
@socketio.on('connect')
def handle_connect():
    messages = Message.query.all()
    history = [{'username': msg.username, 'content': msg.content} for msg in messages]
    emit('load_history', history)

# When a new message is received
@socketio.on('send_message')
def handle_message(data):
    username = data.get('username', 'Anonymous')
    content = data.get('content', '').strip()
    
    if content:
        # Save to SQLite database
        new_msg = Message(username=username, content=content)
        db.session.add(new_msg)
        db.session.commit()
        
        # Broadcast to all connected clients
        emit('receive_message', {'username': username, 'content': content}, broadcast=True)

if __name__ == '__main__':
    socketio.run(app, debug=True)