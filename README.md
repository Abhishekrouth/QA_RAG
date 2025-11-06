# Question Answering App (RAG)

This is a Flask based Question Answering Application (Retrieval-Augmented Generation [RAG]),
It allows users to ask questions directly from custom text or uploaded files (.pdf/.txt), 
It uses BERT for context aware answers and ChromaDB for document retrieval. Also I've used
Streamlit for easy interaction.

## Features

* @app.route('/') [GET]: To display a welcome message and confirm that the backend server is running.

* @app  .route('/ask') [POST]: Performs question answering using a given context and question directly without file upload.

* @app.route('/start_session') [POST]: To start a session

* @app.route('/ask_session') [POST]: To ask questions from the uploaded file
   
    Upload Documents (TXT/PDF):
    
    Ask Questions from Uploaded Files:
    
    Retrieves the best possible answer using context embedding and BERT model.

* @app.route('/list_sessions') [GET]: Returns a list of all stored sessions.

* @app.route('/clear_session/<name>') [GET]: Clears the conversation history of a specific session without deleting it.

* @app.route('/delete_session/<name>') [GET]: Deletes a specific session and its stored history.

* Streamlit: A simple UI built using Streamlit provides two 
  main interaction modes:
    1. Text Mode
    Directly enter a context and question.
    The app sends requests to /ask endpoint and displays the answer with confidence.

    2. File Mode: Offers multiple options:

    * Start/Resume Session: Begin or continue a session.
    * Upload Documents: Upload .pdf or .txt files to be stored in ChromaDB
    * Ask Question: Query across uploaded documents.
    * List Sessions: View all existing sessions.
    * Clear/Delete Sessions: Manage stored sessions easily.

## Technologies Used

1. Flask: Backend REST API framework
2. Hugging Face(Transformers): google-bert/bert-large-cased-whole-word-masking-finetuned-squad
3. ChromaDB: Vector store for document retrieva
4. SentenceTransformer (all-MiniLM-L6-v2): for text embeddings
5. PyPDF2: PDF text extraction
6. UUID & JSON: Session management
7. Streamlit: Interactive frontend interface


### Example Use Case

This project can be used for:

1. Extracting information from PDFs, reports, or manuals
2. AI-driven knowledge retrieval across stored datasets

### Sample output:

![alt text](images/output.jpg)