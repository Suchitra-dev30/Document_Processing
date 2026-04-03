from fastapi import APIRouter, UploadFile, File
from fastapi.responses import FileResponse
from app.controllers.extraction_controller import extract_document
from app.services.mapping_service import build_patent
import json
import os


router = APIRouter(prefix="/api", tags=["Extraction"])



@router.post("/extract")
async def extract_pdf(file: UploadFile = File(...)):
    
    result = await extract_document(file)

    return {
        "data": result
    }

@router.post("/generate-patent")
async def generate_patent(file: UploadFile = File(...)):

    # -----------------------------
    # 📥 EXTRACT DATA FROM PDF
    # -----------------------------
    extracted = await extract_document(file)

    if "error" in extracted:
        return extracted

    # -----------------------------
    # 🧠 BUILD PATENT + DOCX
    # -----------------------------
    result = build_patent(extracted)

    return result
