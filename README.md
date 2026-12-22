# DocuMind – AI Document Assistant

An AI-powered document assistant that allows users to upload PDF documents and ask questions using Retrieval-Augmented Generation (RAG).

DocuMind retrieves relevant information from uploaded documents and generates context-aware answers using Large Language Models (LLMs).

## Features

- PDF document upload and processing
- Intelligent document question answering
- Retrieval-Augmented Generation (RAG)
- Hybrid search using BM25 and vector similarity
- Reciprocal Rank Fusion (RRF)
- Cross-Encoder reranking
- Source references with page numbers
- React-based interactive interface
- FastAPI backend
- Document validation and error handling

## Tech Stack

**Frontend**
- React
- JavaScript
- CSS

**Backend**
- Python
- FastAPI

**AI & Retrieval**
- Retrieval-Augmented Generation (RAG)
- Sentence Transformers
- ChromaDB
- BM25
- Reciprocal Rank Fusion
- Cross-Encoder Reranking
- Groq LLM API

## How It Works

1. Upload a PDF document.
2. Extract text and split it into chunks.
3. Generate embeddings for document chunks.
4. Store embeddings in ChromaDB.
5. Retrieve relevant chunks using hybrid search.
6. Combine and rerank retrieved results.
7. Generate an answer using the Groq LLM.
8. Display the answer with source references.

## Project Structure

```text
AI-Document-Assistant/
│
├── app/
│   ├── rag/
│   ├── services/
│   ├── config.py
│   └── main.py
│
├── frontend-react/
│   ├── src/
│   └── package.json
│
├── frontend/
│   └── streamlit_app.py
│
├── tests/
├── data/
├── requirements.txt
├── .env.example
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sriharshinikalava/DocuMind-AI-Document-Assistant.git

cd DocuMind-AI-Document-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install backend dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your Groq API key and model name to the `.env` file.

**Never commit your actual API keys to GitHub.**

### 5. Run the backend

```bash
uvicorn app.main:app --reload
```

Backend API documentation:

`http://127.0.0.1:8000/docs`

### 6. Run the React frontend

Open another terminal:

```bash
cd frontend-react
npm install
npm run dev
```

Open the local URL displayed by Vite.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/documents/upload` | Upload PDF |
| POST | `/ask` | Ask questions |
| DELETE | `/documents/reset` | Reset documents |

## Future Improvements

- Support for multiple document uploads
- Conversation history
- Improved retrieval optimization
- Deployment to cloud platforms

---

## 📸 Application Screenshots

### 1. Home Page
![Home Page](Home.png)

### 2. AI Answer with Source References
![AI Answer](Answer.png)

### 3. Chat Conversation
![Chat Conversation](Sources.png)

## Author

**Sri Harshini Kalava**

GitHub: [@sriharshinikalava](https://github.com/sriharshinikalava)

---

*Built as an AI-powered document question-answering project using Retrieval-Augmented Generation.*
