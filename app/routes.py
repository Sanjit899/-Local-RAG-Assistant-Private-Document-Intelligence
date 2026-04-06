import os
from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename
from pymongo import MongoClient
from datetime import datetime
from .utils import extract_text_from_pdf, allowed_file, chunk_text
from .engine import generate_embeddings, build_vector_db, retrieve_context, generate_answer

main_bp = Blueprint('main', __name__)

# Initialize MongoDB Client
client = MongoClient(os.getenv('MONGO_URI', 'mongodb://localhost:27017/'))
db = client['rag_db']
docs_collection = db['documents']
# NEW: Collection for storing chat history
chat_collection = db['conversations']

@main_bp.route('/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file part"}), 400
        
        file = request.files['file']
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            
            # Absolute paths for Windows stability
            base_dir = os.path.abspath(os.path.dirname(__file__))
            upload_path = os.path.join(base_dir, '..', 'data', 'uploads', filename)
            os.makedirs(os.path.dirname(upload_path), exist_ok=True)
            
            file.save(upload_path)

            # 1. Process Document
            raw_text = extract_text_from_pdf(upload_path)
            if not raw_text:
                return jsonify({"error": "No text could be extracted from PDF"}), 400
                
            text_chunks = chunk_text(raw_text)

            # 2. Store Metadata in MongoDB
            document_data = {
                "filename": filename,
                "chunks": text_chunks,
                "uploaded_at": datetime.utcnow()
            }
            docs_collection.insert_one(document_data)

            # 3. Create Embeddings
            embeddings = generate_embeddings(text_chunks)
            
            # 4. Sync with Vector DB (FAISS + Metadata JSON)
            build_vector_db(embeddings, text_chunks)

            return jsonify({
                "message": "File processed and indexed successfully",
                "chunks_created": len(text_chunks)
            }), 200

    except Exception as e:
        print(f"\n!!! UPLOAD ERROR: {str(e)} !!!")
        return jsonify({"error": str(e)}), 500

@main_bp.route('/query', methods=['POST'])
def query_rag():
    try:
        data = request.json
        user_query = data.get('query')

        if not user_query:
            return jsonify({"error": "No query provided"}), 400

        # 1. Retrieve text chunks directly from the engine
        retrieved_chunks = retrieve_context(user_query)
        
        if retrieved_chunks is None:
            return jsonify({"error": "No index found. Please upload a PDF first."}), 404

        if not retrieved_chunks:
            return jsonify({
                "answer": "I couldn't find relevant information in the uploaded file.", 
                "sources": []
            }), 200

        # 2. Generate Answer using LLM
        answer = generate_answer(user_query, retrieved_chunks)

        # 3. NEW: Save Interaction to MongoDB Chat History
        chat_log = {
            "query": user_query,
            "answer": answer,
            "sources": retrieved_chunks,
            "timestamp": datetime.utcnow()
        }
        chat_collection.insert_one(chat_log)

        return jsonify({
            "answer": answer,
            "sources": retrieved_chunks
        }), 200
        
    except Exception as e:
        print(f"Query Error: {str(e)}")
        return jsonify({"error": "Processing error"}), 500

@main_bp.route('/history', methods=['GET'])
def get_chat_history():
    """NEW: Endpoint to fetch the last 20 chat messages."""
    try:
        # Fetch latest chats, sorted by newest first
        history = list(chat_collection.find().sort('timestamp', -1).limit(20))
        
        # Convert MongoDB ObjectIds to strings so they are JSON serializable
        for item in history:
            item['_id'] = str(item['_id'])
            
        return jsonify(history), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@main_bp.route('/search', methods=['GET'])
def search_test():
    """Simple test route to see what the vector DB retrieves."""
    query = request.args.get('q')
    if not query:
        return jsonify({"error": "No query provided"}), 400

    results = retrieve_context(query)
    return jsonify({
        "query": query,
        "retrieved_chunks": results
    }), 200