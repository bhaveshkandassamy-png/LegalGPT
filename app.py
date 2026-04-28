from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os, json, smtplib, uuid
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from rag_engine import RAGEngine
from doc_generator import generate_pdf_document

app = Flask(__name__)
app.secret_key = 'legalgpt-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///legalgpt.db'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['GENERATED_FOLDER'] = 'generated_docs'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

db = SQLAlchemy(app)
rag = RAGEngine()

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['GENERATED_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

# ─── Models ───────────────────────────────────────────────
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='user')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    filename = db.Column(db.String(200))
    original_name = db.Column(db.String(200))
    doc_type = db.Column(db.String(50))
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class ChatHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    question = db.Column(db.Text)
    answer = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class Advocate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    specialty = db.Column(db.String(100))
    location = db.Column(db.String(100))
    experience = db.Column(db.Integer)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    rating = db.Column(db.Float, default=4.5)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ─── Auth Routes ──────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        user = User.query.filter_by(email=data['email']).first()
        if user and check_password_hash(user.password, data['password']):
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['user_role'] = user.role
            return jsonify({'success': True, 'role': user.role})
        return jsonify({'success': False, 'message': 'Invalid credentials'})
    return render_template('login.html')

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'success': False, 'message': 'Email already exists'})
    user = User(
        name=data['name'],
        email=data['email'],
        password=generate_password_hash(data['password'])
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# ─── Dashboard ────────────────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    user = User.query.get(session['user_id'])
    docs = Document.query.filter_by(user_id=user.id).order_by(Document.uploaded_at.desc()).limit(5).all()
    chats = ChatHistory.query.filter_by(user_id=user.id).count()
    return render_template('dashboard.html', user=user, docs=docs, chat_count=chats)

# ─── Document Upload ──────────────────────────────────────
@app.route('/upload', methods=['POST'])
@login_required
def upload_document():
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file provided'})
    file = request.files['file']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({'success': False, 'message': 'Invalid file type'})
    filename = f"{uuid.uuid4()}_{secure_filename(file.filename)}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    # Index into RAG
    rag.index_document(filepath, session['user_id'])
    doc = Document(
        user_id=session['user_id'],
        filename=filename,
        original_name=file.filename,
        doc_type=file.filename.rsplit('.', 1)[1].lower()
    )
    db.session.add(doc)
    db.session.commit()
    return jsonify({'success': True, 'message': f'"{file.filename}" uploaded and indexed!'})

@app.route('/documents')
@login_required
def get_documents():
    docs = Document.query.filter_by(user_id=session['user_id']).order_by(Document.uploaded_at.desc()).all()
    return jsonify([{
        'id': d.id, 'name': d.original_name,
        'type': d.doc_type, 'date': d.uploaded_at.strftime('%d %b %Y')
    } for d in docs])

# ─── Chat / RAG ───────────────────────────────────────────
@app.route('/chat')
@login_required
def chat_page():
    return render_template('chat.html', user_name=session.get('user_name'))

@app.route('/ask', methods=['POST'])
@login_required
def ask():
    data = request.get_json()
    question = data.get('question', '').strip()
    if not question:
        return jsonify({'answer': 'Please ask a valid question.'})
    answer = rag.query(question, session['user_id'])
    chat = ChatHistory(user_id=session['user_id'], question=question, answer=answer)
    db.session.add(chat)
    db.session.commit()
    return jsonify({'answer': answer})

@app.route('/chat/history')
@login_required
def chat_history():
    chats = ChatHistory.query.filter_by(user_id=session['user_id']).order_by(ChatHistory.timestamp.desc()).limit(20).all()
    return jsonify([{
        'question': c.question, 'answer': c.answer,
        'time': c.timestamp.strftime('%d %b %Y, %H:%M')
    } for c in chats])

# ─── Document Generation ──────────────────────────────────
@app.route('/generate')
@login_required
def generate_page():
    return render_template('generate.html', user_name=session.get('user_name'))

@app.route('/generate/document', methods=['POST'])
@login_required
def generate_document():
    data = request.get_json()
    doc_type = data.get('type', 'contract')
    details = data.get('details', {})
    filepath = generate_pdf_document(doc_type, details, app.config['GENERATED_FOLDER'])
    filename = os.path.basename(filepath)
    return jsonify({'success': True, 'filename': filename, 'download_url': f'/download/{filename}'})

@app.route('/download/<filename>')
@login_required
def download_file(filename):
    filepath = os.path.join(app.config['GENERATED_FOLDER'], filename)
    return send_file(filepath, as_attachment=True)

# ─── Advocate Search ──────────────────────────────────────
@app.route('/advocates')
@login_required
def advocates_page():
    return render_template('advocate.html', user_name=session.get('user_name'))

@app.route('/advocates/search')
@login_required
def search_advocates():
    specialty = request.args.get('specialty', '')
    location = request.args.get('location', '')
    query = Advocate.query
    if specialty:
        query = query.filter(Advocate.specialty.ilike(f'%{specialty}%'))
    if location:
        query = query.filter(Advocate.location.ilike(f'%{location}%'))
    advocates = query.all()
    return jsonify([{
        'id': a.id, 'name': a.name, 'specialty': a.specialty,
        'location': a.location, 'experience': a.experience,
        'email': a.email, 'phone': a.phone, 'rating': a.rating
    } for a in advocates])

# ─── Email Communication ──────────────────────────────────
@app.route('/send-email', methods=['POST'])
@login_required
def send_email():
    data = request.get_json()
    # Draft AI letter via RAG
    prompt = f"Draft a formal legal letter to {data['to_name']} regarding: {data['subject']}. Details: {data['details']}"
    letter_content = rag.query(prompt, session['user_id'])
    try:
        msg = MIMEMultipart()
        msg['From'] = data.get('from_email', 'legalgpt@demo.com')
        msg['To'] = data['to_email']
        msg['Subject'] = data['subject']
        msg.attach(MIMEText(letter_content, 'plain'))
        # For demo — print instead of actually sending
        print(f"[EMAIL DEMO] To: {data['to_email']}\nSubject: {data['subject']}\n{letter_content}")
        return jsonify({'success': True, 'letter': letter_content})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e), 'letter': letter_content})

# ─── Admin Panel ──────────────────────────────────────────
@app.route('/admin')
@login_required
def admin_panel():
    if session.get('user_role') != 'admin':
        return redirect(url_for('dashboard'))
    users = User.query.count()
    docs = Document.query.count()
    chats = ChatHistory.query.count()
    advocates = Advocate.query.count()
    return render_template('admin.html', stats={
        'users': users, 'docs': docs, 'chats': chats, 'advocates': advocates
    })

@app.route('/admin/users')
@login_required
def admin_users():
    if session.get('user_role') != 'admin':
        return jsonify({'error': 'Unauthorized'})
    users = User.query.all()
    return jsonify([{'id': u.id, 'name': u.name, 'email': u.email, 'role': u.role,
                     'joined': u.created_at.strftime('%d %b %Y')} for u in users])

# ─── Init DB & Seed ───────────────────────────────────────
def seed_advocates():
    if Advocate.query.count() == 0:
        advocates_data = [
            Advocate(name="Adv. Priya Sharma", specialty="Corporate Law", location="Chennai", experience=12, email="priya@law.com", phone="9876543210", rating=4.8),
            Advocate(name="Adv. Rajesh Kumar", specialty="Criminal Law", location="Mumbai", experience=8, email="rajesh@law.com", phone="9876543211", rating=4.6),
            Advocate(name="Adv. Meena Iyer", specialty="Family Law", location="Bangalore", experience=15, email="meena@law.com", phone="9876543212", rating=4.9),
            Advocate(name="Adv. Suresh Patel", specialty="Property Law", location="Delhi", experience=10, email="suresh@law.com", phone="9876543213", rating=4.5),
            Advocate(name="Adv. Kavitha Nair", specialty="Labour Law", location="Puducherry", experience=6, email="kavitha@law.com", phone="9876543214", rating=4.7),
            Advocate(name="Adv. Arun Menon", specialty="IP Law", location="Hyderabad", experience=9, email="arun@law.com", phone="9876543215", rating=4.4),
            Advocate(name="Adv. Deepa Rao", specialty="Tax Law", location="Chennai", experience=11, email="deepa@law.com", phone="9876543216", rating=4.8),
            Advocate(name="Adv. Vikram Singh", specialty="Constitutional Law", location="Delhi", experience=20, email="vikram@law.com", phone="9876543217", rating=5.0),
        ]
        for a in advocates_data:
            db.session.add(a)
        # Seed admin user
        admin = User(name="Admin", email="admin@legalgpt.com",
                     password=generate_password_hash("admin123"), role="admin")
        db.session.add(admin)
        db.session.commit()

with app.app_context():
    db.create_all()
    seed_advocates()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
