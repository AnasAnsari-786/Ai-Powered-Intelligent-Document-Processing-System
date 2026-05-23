# AI-Powered Intelligent Document Processing System

A full-stack Retrieval-Augmented Generation (RAG) system that allows users to upload PDF documents and ask questions about them using a local LLM.

The system performs semantic search over document embeddings and returns grounded answers with citations.

---

## Demo

![Demo](assets/demo.png)

---

## Interface

![Dashboard](assets/dashboard.png)

---

## Features

• Upload and index PDF documents  
• Automatic chunking and embeddings  
• Semantic vector search  
• Grounded answers with citations  
• Local LLM inference using Ollama  
• FastAPI backend  
• Custom JavaScript frontend UI  

---

## Architecture
PDF → Loader → Chunking → Embeddings → Vector DB
↓
Semantic Search
↓
Local LLM (Ollama)
↓
Answer + Citations

---

## Tech Stack

Backend

- Python
- FastAPI
- LangChain
- ChromaDB
- Ollama
- Llama 3.2

Frontend

- HTML
- CSS
- JavaScript

---

## Project Structure
app/
├── api/
├── services/
├── models/
├── core/

frontend/
├── index.html
├── app.js
├── styles.css

data/
├── uploads

assets/
├── dashboard.png
├── demo.png


---