# 🤖 Local RAG Assistant

A private, high-performance **Retrieval-Augmented Generation (RAG)** system built to chat with your PDF documents 100% locally. No API keys, no data leaks, and no subscription fees.

---

## 🚀 Overview
This project is a full-stack AI application that allows users to upload PDF documents and ask questions about their content. The system uses **Semantic Search** to find relevant parts of the document and a **Local Large Language Model (LLM)** to generate human-like answers based strictly on the provided context.



---

## 🛠️ Built With
* **Backend:** Python & Flask
* **Database:** MongoDB (Chat History & Metadata)
* **Vector Engine:** FAISS (Facebook AI Similarity Search)
* **Embeddings:** `sentence-transformers/all-MiniLM-L6-v2`
* **LLM:** `TinyLlama-1.1B-Chat-v1.0` (Quantized to 4-bit)
* **Frontend:** HTML5, CSS3, Vanilla JavaScript

---

## 📈 Development Journey (Phase-by-Phase)

### Phase 1: Environment & Backbone
Established the project structure using a modular Flask architecture and set up a Virtual Environment (`venv`) to manage dependencies.

### Phase 2: PDF Processing Pipeline
Developed a utility layer to handle file uploads. Integrated `PyMuPDF` for high-speed text extraction and implemented a recursive character splitter to break documents into manageable "chunks."

### Phase 3: Vector Intelligence
Integrated **FAISS** to handle high-dimensional vector storage. This allows the system to search through thousands of document chunks in milliseconds using mathematical similarity.

### Phase 4: Database Integration
Connected **MongoDB** to store document metadata and persistent chat history. This transformed the app from a simple script into a "stateful" application that remembers previous user interactions.

### Phase 5: The RAG Engine
Connected the **TinyLlama** LLM. Developed a strict "System Prompt" to ensure the AI only answers using the provided PDF context, effectively eliminating "hallucinations."

### Phase 6: Professional UI/UX
Built a modern, responsive web interface featuring:
* **Sidebar:** Real-time chat history retrieval from MongoDB.
* **Chat Interface:** Clean, bubble-style messaging.
* **Management:** Integrated PDF upload and processing status.

### Phase 7: Optimization (Current State)
Implemented **4-bit Quantization** using `bitsandbytes`. This reduced the model's RAM footprint and significantly increased inference speed on local hardware.

---

## ⚙️ Installation & Setup

1.  **Clone the Repository:**
    ```bash
    git clone <your-repo-url>
    cd rag-assistant
    ```

2.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    # Special requirements for 4-bit speed:
    pip install bitsandbytes accelerate
    ```

3.  **Configure MongoDB:**
    Ensure MongoDB is running locally on `mongodb://localhost:27017/`.

4.  **Run the Application:**
    ```bash
    python run.py
    ```

---

## 💡 How to Use
1.  **Upload:** Drag and drop a text-based PDF into the upload section.
2.  **Wait:** The system will extract text, create embeddings, and update the FAISS index.
3.  **Chat:** Ask a specific question about the PDF. The system will retrieve the most relevant chunks and generate a grounded answer.
4.  **History:** View your past queries in the sidebar; they are automatically saved to your local database.

---

## 🔒 Privacy Note
Everything stays on your machine. The models are downloaded once and then run locally. Your documents and chat history never leave your local MongoDB instance.

## here is 📂 Project Structure
rag-assistant/
├── app/
│   ├── __init__.py          # Flask App Factory
│   ├── routes.py            # API Endpoints (Upload, Query, History)
│   ├── engine.py            # AI Logic (FAISS, LLM, Embeddings)
│   └── utils.py             # PDF Extraction & Text Chunking
├── data/
│   ├── uploads/             # Permanent storage for PDFs
│   └── vector_db/           # FAISS Index & Metadata JSON
├── frontend/
│   ├── index.html           # Main UI
│   ├── style.css            # Custom Dark-Mode Styling
│   └── script.js            # Frontend Logic & API Fetch
├── run.py                   # Server Entry Point
└── requirements.txt         # Dependency List

##  here is more deep details about ⚙️ Installation & Setup
1. Prerequisites
Python 3.10 or higher.

MongoDB installed and running locally on port 27017.

2. Install Dependencies
# Clone the repository
git clone <your-repo-url>
cd rag-assistant

# Create and activate Virtual Environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
pip install bitsandbytes accelerate

3. Run the App
Bash
python run.py
Access the UI by opening frontend/index.html via Live Server or opening the file directly in your browser.

💡 Usage Guide
Upload: Use the "Upload PDF" button to process a document.

Verify: Check the VS Code terminal to see the "Chunks Created" confirmation.

Chat: Ask a question in the input box. The assistant will retrieve the relevant text and generate an answer.

History: Use the sidebar to see your past interactions, which are pulled directly from MongoDB.

🔒 Security & Privacy
This application is designed for sensitive data. No data is sent to OpenAI, Google, or any other third party. Your documents stay on your hard drive.

📜 License
Distributed under the MIT License. See LICENSE for more information.