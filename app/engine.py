import os
import json
import faiss
import numpy as np
import torch
from sentence_transformers import SentenceTransformer
from transformers import pipeline, BitsAndBytesConfig

# ==============================
# CONFIG & PATHS
# ==============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(BASE_DIR, "..", "data", "vector_db", "index.faiss")
METADATA_PATH = os.path.join(BASE_DIR, "..", "data", "vector_db", "metadata.json")

# Ensure directories exist
os.makedirs(os.path.dirname(INDEX_PATH), exist_ok=True)

# ==============================
# LOAD MODELS (Optimized)
# ==============================
# 1. Embedding Model (Stays the same, very efficient)
embed_model = SentenceTransformer('all-MiniLM-L6-v2')

# 2. Setup 4-bit Quantization Config (The Speed Booster)
# This requires: pip install bitsandbytes accelerate
quant_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16
)

# 3. Load LLM Generator with Quantization
# Note: device_map="auto" handles shifting parts of the model to GPU/CPU automatically
generator = pipeline(
    "text-generation", 
    model="TinyLlama/TinyLlama-1.1B-Chat-v1.0", 
    model_kwargs={"quantization_config": quant_config} if torch.cuda.is_available() else {},
    device_map="auto" if torch.cuda.is_available() else None,
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
)

# ==============================
# EMBEDDING & METADATA LOGIC
# ==============================
def generate_embeddings(text_list):
    """Converts text chunks into float32 vectors."""
    embeddings = embed_model.encode(text_list)
    return np.array(embeddings).astype('float32')

def save_metadata(new_metadata, overwrite=False):
    """Saves metadata (text chunks) to JSON."""
    if overwrite:
        metadata = new_metadata
    else:
        if os.path.exists(METADATA_PATH):
            with open(METADATA_PATH, "r") as f:
                metadata = json.load(f)
            metadata.extend(new_metadata)
        else:
            metadata = new_metadata

    with open(METADATA_PATH, "w") as f:
        json.dump(metadata, f, indent=2)

# ==============================
# BUILD / UPDATE VECTOR DB
# ==============================
def build_vector_db(embeddings, text_chunks):
    """Creates/Updates FAISS index and stores corresponding text."""
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    faiss.write_index(index, INDEX_PATH)
    save_metadata(text_chunks, overwrite=True)
    return INDEX_PATH

# ==============================
# RETRIEVE CONTEXT
# ==============================
def retrieve_context(query, k=3):
    """Finds the most relevant chunks from the FAISS index."""
    if not os.path.exists(INDEX_PATH) or not os.path.exists(METADATA_PATH):
        return None

    index = faiss.read_index(INDEX_PATH)
    with open(METADATA_PATH, "r") as f:
        metadata = json.load(f)
    
    query_vector = embed_model.encode([query]).astype('float32')
    distances, indices = index.search(query_vector, k)
    
    retrieved_chunks = []
    for idx in indices[0]:
        if idx != -1 and idx < len(metadata):
            retrieved_chunks.append(metadata[idx])
            
    return retrieved_chunks

# ==============================
# GENERATE ANSWER (Optimized RAG)
# ==============================
def generate_answer(query, context_chunks):
    """Combines context and query to generate a grounded, fast response."""
    if not context_chunks:
        return "I don't have enough information in the documents."

    context_text = "\n".join([f"- {c}" for c in context_chunks])

    # Simplified, shorter prompt to speed up generation time
    prompt = f"<|system|>\nAnswer briefly using ONLY the context:\n{context_text}</s>\n<|user|>\n{query}</s>\n<|assistant|>\n"

    outputs = generator(
        prompt,
        max_new_tokens=150, # Reduced for faster response
        do_sample=True,
        temperature=0.1,    # Lower temperature makes the AI more decisive and faster
        repetition_penalty=1.1,
        return_full_text=False
    )

    full_response = outputs[0]['generated_text']
    # Cleaning up the response to ensure we only get the assistant's part
    answer = full_response.strip()

    return answer