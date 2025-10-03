from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit

# Initialisation
app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

# Variables globales
current_question = None
results = {}       # {username: answer}
usernames = set()  # ensemble de pseudos enregistrés

# Route admin protégée par mot de passe
ADMIN_PASSWORD = "Pixiedodo37"

@app.route('/admin')
def admin():
    password = request.args.get("password", "")
    if password != ADMIN_PASSWORD:
        return "Access denied. Wrong password.", 403
    return render_template('admin.html')

# Route student
@app.route('/student')
def student():
    return render_template('student.html')

# Enregistrement des pseudos
@socketio.on('register')
def handle_register(data):
    username = data['username']
    usernames.add(username)
    emit('updateUsers', list(usernames), broadcast=True)

# Nouvelle question
@socketio.on('question')
def handle_question(data):
    global current_question, results
    current_question = data
    results = {}
    emit('newQuestion', current_question, broadcast=True)
    emit('updateResults', results, broadcast=True)

# Réponses des élèves
# Réponses des élèves
@socketio.on('answer')
def handle_answer(data):
    username = data['username']
    answer = data['answer']
    question = data.get('question', current_question['question'] if current_question else "Unknown")
    results[username] = {"answer": answer, "question": question}
    emit('updateResults', results, broadcast=True)


# Lancement serveur
if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)
