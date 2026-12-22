
import uuid

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from app.config import UPLOAD_DIR
from app.services.document_service import extract_text_from_pdf
from app.rag.chunking import create_chunks
from app.rag.engine import add_chunks, ask_question, reset_collection


app = FastAPI(
    title="AI Document Assistant",
    description="Chat with your PDF documents using RAG",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {
        "message": "AI Document Assistant API is running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.delete("/documents/reset")
async def reset_documents():
    try:
        reset_collection()

        return {
            "message": "Document collection reset successfully."
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Collection reset failed: {str(error)}"
        )


@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}.pdf"

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File size must be below 10 MB."
        )

    file_path.write_bytes(content)

    try:
        # Extract text from the newly uploaded PDF
        pages = extract_text_from_pdf(str(file_path))

        if not pages:
            raise HTTPException(
                status_code=400,
                detail="No readable text found in this PDF."
            )

        all_chunks = []
        all_page_numbers = []

        for page_data in pages:
            page_chunks = create_chunks(page_data["text"])

            all_chunks.extend(page_chunks)
            all_page_numbers.extend(
                [page_data["page"]] * len(page_chunks)
            )

        if not all_chunks:
            raise HTTPException(
                status_code=400,
                detail="No text chunks could be created from this PDF."
            )

        # IMPORTANT:
        # Remove previous document data before indexing the new PDF.
        reset_collection()

        # Store only the newly uploaded PDF chunks
        total = add_chunks(
            all_chunks,
            file.filename,
            all_page_numbers
        )

        return {
            "message": "Document uploaded successfully. Previous document data cleared.",
            "filename": file.filename,
            "pages_processed": len(pages),
            "chunks_created": total
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}"
        )


@app.post("/ask")
def ask(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        result = ask_question(question)
        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Question processing failed: {str(error)}"
        )
