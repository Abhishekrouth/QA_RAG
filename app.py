from flask import Flask, request, jsonify
from transformers import pipeline
import PyPDF2
import uuid
import chromadb
from chromadb.utils import embedding_functions
import json
import os

chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="docs_collection",
embedding_function=embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
)

model = "google-bert/bert-large-cased-whole-word-masking-finetuned-squad"
qa_pipeline = pipeline("question-answering", model=model)

app = Flask(__name__)
SESSIONS_FILE = "sessions.json"

def load_sessions():
    if os.path.exists(SESSIONS_FILE):
        with open(SESSIONS_FILE, "r") as f:
            return json.load(f)
    return {}

def save_sessions():
    with open(SESSIONS_FILE, "w") as f:
        json.dump(sessions, f)

sessions = load_sessions()

def extract_text(uploaded_file):
    if uploaded_file.filename.endswith(".txt"):
        return uploaded_file.read().decode("utf-8")
    
    elif uploaded_file.filename.endswith(".pdf"):
        reader = PyPDF2.PdfReader(uploaded_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + " "
        return text
    else:
        return None
        
def split_text(text, max_length=500):
    words = text.split()
    for i in range(0, len(words), max_length):
        yield " ".join(words[i:i + max_length])

@app.route('/', methods = ['GET'])
def home():
    return "Welcome to Question Answering APP"
    
@app.route('/ask', methods=['POST'])
def ask_questions():
    context = request.form['context']
    question = request.form['question']
    result = qa_pipeline(question=question, context=context)
    return jsonify({"Answer": result['answer'], "confidence_score": result['score'], "Start": result['start'],"End":result['end']})

@app.route('/start_session', methods=['POST'])
def start_session():
    data = request.json
    name = data.get("name")
    if not name:
        return jsonify({"error": "Session name required"}), 400
    if name not in sessions:
        sessions[name] = {"id": str(uuid.uuid4()), "history": []}
        save_sessions()
    return jsonify({"session_name": name, "session_id": sessions[name]["id"]})

@app.route('/ask_session', methods=['POST'])
def ask_session():
    data = request.get_json()
    if "files" in data:
        uploaded_files = data["files"]
        stored_files = []
        for f in uploaded_files:
            text = f["content"]
            doc_name = f["filename"]
            for chunk in split_text(text):
                collection.add(
                    documents=[chunk],
                    metadatas=[{"source": doc_name}],
                    ids=[str(uuid.uuid4())]
                )
            stored_files.append(doc_name)
        return jsonify({"message": "Files uploaded successfully", "stored_files": stored_files})
    
    name = data.get("name")
    question = data.get("question")

    if not name or name not in sessions:
        return jsonify({"error": "Invalid session name"}), 400

    history = sessions[name]["history"]

    results = collection.query(query_texts=[question], n_results=5)
    answers = []

    for i, context in enumerate(results['documents'][0]):
        qa_result = qa_pipeline(question=question, context=context)
        answers.append({
            "answer": qa_result['answer'],
            "confidence_score": qa_result['score'],
            "source_doc": results['metadatas'][0][i]['source']
        })

    best_answer = max(answers, key=lambda x: x['confidence_score'])

    history.append({
        "question": question,
        "answer": best_answer['answer'],
        "source_doc": best_answer['source_doc']
    })
    save_sessions()

    return jsonify({
        "answer": best_answer['answer'],
        "history": history
    })

@app.route('/list_sessions', methods=['GET'])
def list_sessions():
    return jsonify({"sessions": list(sessions.keys())})

@app.route('/clear_session/<name>', methods=['GET'])
def clear_session(name):
    if name in sessions:
        sessions[name]["history"] = []
        save_sessions()
        return f"Session {name} cleared."
    return "Invalid session name", 400

@app.route('/delete_session/<name>', methods=['GET'])
def delete_session(name):
    if name in sessions:
        del sessions[name]
        save_sessions()
        return f"Session {name} deleted."
    return "Invalid session name", 400


if __name__ == '__main__':
    app.run(debug=True)