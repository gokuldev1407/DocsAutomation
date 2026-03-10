from fastapi import APIRouter, UploadFile, File
import uvicorn

from app.service.DocsService import DocsService

router = APIRouter()

@router.post("/upload-file")
async def upload_file(docs: UploadFile = File(...)) -> dict:
    file_name = docs.filename

    service = DocsService()
    if file_name.__contains__(".pdf"):
        result = service.read_pdf_fields(docs)
    else:
        result = service.read_image_fields(docs)
    return result


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)


