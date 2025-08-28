from flask import Blueprint, render_template, flash, request, redirect, url_for
from flask_login import login_required, current_user
from .models import Session, Document
from . import db
import os
from werkzeug.utils import secure_filename

views = Blueprint('views', __name__, template_folder=r'E:\Practice\website\templates')

UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@views.route('/', methods=['GET', 'POST'])
@login_required
def sessions():
    if request.method == 'POST':
        name = request.form.get('name')
        criteria = request.form.get('criteria')
        new_session = Session(name=name, criteria=criteria, user_id=current_user.id)
        db.session.add(new_session)
        db.session.commit()
        flash('Session created!', category='success')
        return redirect(url_for('views.sessions'))
    user_sessions = Session.query.filter_by(user_id=current_user.id).all()
    return render_template("sessions.html", sessions=user_sessions, user=current_user)

@views.route('/sessions/<int:session_id>', methods=['GET', 'POST'])
@login_required
def session_detail(session_id):
    session = Session.query.get_or_404(session_id)
    if request.method == 'POST':
        # Update criteria
        session.criteria = request.form.get('criteria')
        db.session.commit()
        flash('Criteria updated!', category='success')
    documents = Document.query.filter_by(session_id=session_id).all()
    return render_template("session_detail.html", session=session, documents=documents, user=current_user)

@views.route('/sessions/<int:session_id>/upload', methods=['POST'])
@login_required
def upload_documents(session_id):
    session = Session.query.get_or_404(session_id)
    files = request.files.getlist('documents')
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            user_folder = os.path.join(UPLOAD_FOLDER, str(current_user.id), str(session_id))
            os.makedirs(user_folder, exist_ok=True)
            filepath = os.path.join(user_folder, filename)
            file.save(filepath)
            new_doc = Document(session_id=session_id, filename=filename, filepath=filepath)
            db.session.add(new_doc)
    db.session.commit()
    flash('Files uploaded!', category='success')
    return redirect(url_for('views.session_detail', session_id=session_id))



import google.generativeai as genai
import numpy as np

# Set your Google API key (keep it secret in production)
genai.configure(api_key="AIzaSyCgat2Pnuojqf0PP2PylQNxB_GH-mG0w3Q")




# Use a hardcoded prompt for scoring
HARDCODED_PROMPT = "machine learning tutorial"


@views.route('/sessions/<int:session_id>/score', methods=['POST'])
@login_required
def score_documents(session_id):
    session = Session.query.get_or_404(session_id)
    documents = Document.query.filter_by(session_id=session_id).all()
    prompt = HARDCODED_PROMPT
    # Get embedding for prompt
    prompt_embedding = genai.embed_content(
        model="models/embedding-001",
        content=prompt,
        task_type="retrieval_document"
    )["embedding"]
    prompt_embedding = np.array(prompt_embedding)
    for doc in documents:
        try:
            with open(doc.filepath, 'r', encoding='utf-8', errors='ignore') as f:
                file_content = f.read()
        except Exception as e:
            file_content = ''
        if file_content:
            doc_embedding = genai.embed_content(
                model="models/embedding-001",
                content=file_content,
                task_type="retrieval_document"
            )["embedding"]
            doc_embedding = np.array(doc_embedding)
            # Compute cosine similarity
            score = float(np.dot(prompt_embedding, doc_embedding) / (np.linalg.norm(prompt_embedding) * np.linalg.norm(doc_embedding)))
            # Normalize score to [0, 1]
            doc.score = (score + 1) / 2
        else:
            doc.score = 0.0
    db.session.commit()
    flash('Documents scored with hardcoded prompt!', category='success')
    return redirect(url_for('views.session_detail', session_id=session_id))

@views.route('/sessions/<int:session_id>/delete_document/<int:doc_id>', methods=['POST'])
@login_required
def delete_document(session_id, doc_id):
    doc = Document.query.get_or_404(doc_id)
    if doc.session_id != session_id:
        flash('Invalid document or session.', category='error')
        return redirect(url_for('views.session_detail', session_id=session_id))
    # Remove file from disk
    try:
        if os.path.exists(doc.filepath):
            os.remove(doc.filepath)
    except Exception as e:
        pass
    db.session.delete(doc)
    db.session.commit()
    flash('Document deleted!', category='success')
    return redirect(url_for('views.session_detail', session_id=session_id))

