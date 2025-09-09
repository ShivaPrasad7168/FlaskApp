from flask import Flask, request, jsonify, abort
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
# Local SQLite DB for demo; change for production (e.g., Postgres)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mydb.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Models
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    comments = db.relationship('Comment', backref='task', cascade="all, delete", lazy=True)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(200), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)

with app.app_context():
    db.create_all()

# Task CRUD endpoints
@app.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data or 'name' not in data:
        return jsonify({"error": "Missing name"}), 400
    task = Task(name=data['name'])
    db.session.add(task)
    db.session.commit()
    return jsonify({"id": task.id, "name": task.name}), 201

@app.route('/tasks', methods=['GET'])
def get_tasks():
    tasks = Task.query.all()
    return jsonify([
        {"id": t.id, "name": t.name}
        for t in tasks
    ])

@app.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    task = Task.query.get_or_404(task_id)
    return jsonify({"id": task.id, "name": task.name})

@app.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json()
    task.name = data.get('name', task.name)
    db.session.commit()
    return jsonify({"id": task.id, "name": task.name})

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted"})

# Comment CRUD endpoints (for a given task)
@app.route('/tasks/<int:task_id>/comments', methods=['POST'])
def add_comment(task_id):
    Task.query.get_or_404(task_id)
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({"error": "Missing text"}), 400
    comment = Comment(text=data['text'], task_id=task_id)
    db.session.add(comment)
    db.session.commit()
    return jsonify({"id": comment.id, "text": comment.text, "task_id": comment.task_id}), 201

@app.route('/tasks/<int:task_id>/comments', methods=['GET'])
def list_comments(task_id):
    Task.query.get_or_404(task_id)
    comments = Comment.query.filter_by(task_id=task_id).all()
    return jsonify([
        {"id": c.id, "text": c.text, "task_id": c.task_id}
        for c in comments
    ])

@app.route('/tasks/<int:task_id>/comments/<int:comment_id>', methods=['GET'])
def get_comment(task_id, comment_id):
    Task.query.get_or_404(task_id)
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first_or_404()
    return jsonify({"id": comment.id, "text": comment.text, "task_id": comment.task_id})

@app.route('/tasks/<int:task_id>/comments/<int:comment_id>', methods=['PUT'])
def edit_comment(task_id, comment_id):
    Task.query.get_or_404(task_id)
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first_or_404()
    data = request.get_json()
    comment.text = data.get('text', comment.text)
    db.session.commit()
    return jsonify({"id": comment.id, "text": comment.text, "task_id": comment.task_id})

@app.route('/tasks/<int:task_id>/comments/<int:comment_id>', methods=['DELETE'])
def delete_comment(task_id, comment_id):
    Task.query.get_or_404(task_id)
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first_or_404()
    db.session.delete(comment)
    db.session.commit()
    return jsonify({"message": "Comment deleted"})

if __name__ == "__main__":
    app.run(debug=True)