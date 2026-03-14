# rag/ingest.py

import os
import json
from sentence_transformers import SentenceTransformer
from llama_index.core import SimpleDirectoryReader
from llama_index.core.node_parser import SentenceSplitter
from utils.database import get_supabase

# Local embedding model (no API needed, ~90MB download)
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

def ingest_pdf_manual(pdf_path: str, machine_id: str, machine_name: str):
    """
    PDF manual ko chunks mein toro aur Supabase mein store karo
    embeddings ke saath.
    """
    supabase = get_supabase()
    print(f"📄 Processing: {machine_name} manual...")

    # PDF load karo
    reader = SimpleDirectoryReader(input_files=[pdf_path])
    documents = reader.load_data()

    # Chunks mein toro
    splitter = SentenceSplitter(chunk_size=400, chunk_overlap=50)
    nodes = splitter.get_nodes_from_documents(documents)
    print(f"✂️  {len(nodes)} chunks created")

    # Har chunk process karo
    for i, node in enumerate(nodes):
        text = node.get_content()
        if len(text.strip()) < 30:
            continue  # Chhote chunks skip karo

        # Embedding generate karo (locally)
        embedding = embedding_model.encode(text).tolist()

        # Supabase mein save karo
        supabase.table("manual_chunks").insert({
            "machine_id": machine_id,
            "content": text,
            "page_number": node.metadata.get("page_label", i),
            "section_title": f"Section {i+1}",
            "embedding": embedding
        }).execute()

        if i % 20 == 0:
            print(f"  ✅ Processed {i}/{len(nodes)} chunks")

    print(f"🎉 Manual ingested successfully for {machine_name}!")