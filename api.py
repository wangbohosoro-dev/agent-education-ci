from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

import multimodal
from main import agent

app = FastAPI(title="Agent éducation Côte d’Ivoire")


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1)
    matiere: str | None = None
    niveau_serie: str | None = None


async def run_agent(question, matiere=None, niveau_serie=None):
    context = [f"Question de l’élève : {question}"]
    if matiere:
        context.append(f"Matière : {matiere}")
    if niveau_serie:
        context.append(f"Niveau et série : {niveau_serie}")
    result = await agent.run("\n".join(context))
    text = getattr(result, "text", None)
    if not text:
        raise HTTPException(status_code=502, detail="L’agent n’a pas pu produire de réponse")
    return text


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/questions")
async def ask_question(request: QuestionRequest):
    answer = await run_agent(request.question, request.matiere, request.niveau_serie)
    return {"answer": answer}


@app.post("/api/questions/image")
async def ask_image(
    image: UploadFile = File(...),
    question: str = Form(...),
    matiere: str | None = Form(None),
    niveau_serie: str | None = Form(None),
):
    data = await image.read()
    if not data:
        raise HTTPException(status_code=400, detail="Image vide")
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image trop volumineuse")
    if image.content_type and not image.content_type.startswith("image/"):
        raise HTTPException(status_code=415, detail="Format image non pris en charge")
    try:
        extracted = multimodal.transcribe_image(data, image.content_type or "")
    except Exception:
        raise HTTPException(status_code=502, detail="La lecture de l’image a échoué")
    if not extracted.strip():
        raise HTTPException(status_code=422, detail="Aucun texte lisible sur l’image")
    prompt = f"Transcription de l’image :\n{extracted}\n\nQuestion de l’élève : {question}"
    answer = await run_agent(prompt, matiere, niveau_serie)
    return {"answer": answer, "extracted_text": extracted}


@app.post("/api/questions/audio")
async def ask_audio(
    audio: UploadFile = File(...),
    question: str = Form(""),
    matiere: str | None = Form(None),
    niveau_serie: str | None = Form(None),
):
    data = await audio.read()
    if not data:
        raise HTTPException(status_code=400, detail="Enregistrement vide")
    if len(data) > 25 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Enregistrement trop volumineux")
    if audio.content_type and not audio.content_type.startswith("audio/"):
        raise HTTPException(status_code=415, detail="Format audio non pris en charge")
    try:
        extracted = multimodal.transcribe_audio(data)
    except Exception:
        raise HTTPException(status_code=502, detail="La transcription de l’enregistrement a échoué")
    if not extracted.strip():
        raise HTTPException(status_code=422, detail="Aucun texte transcrit")
    prompt = f"Transcription de l’enregistrement :\n{extracted}"
    if question.strip():
        prompt += f"\n\nQuestion complémentaire de l’élève : {question}"
    answer = await run_agent(prompt, matiere, niveau_serie)
    return {"answer": answer, "extracted_text": extracted}


@app.get("/")
def index():
    return FileResponse(Path(__file__).resolve().parent / "static" / "index.html")
