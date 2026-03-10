from pypdf import PdfReader
import easyocr
import numpy as np
import cv2
from starlette.datastructures import UploadFile
from starlette.datastructures import UploadFile


class DocsService:

    def __init__(self):
        # Initialize OCR model
        self.reader = easyocr.Reader(['en'], gpu=False)

    def read_pdf_fields(self, docs: UploadFile) -> dict:
        reader = PdfReader(docs.file)
        fields = reader.get_fields()

        form_data = {}

        if not fields:
            return form_data

        for field_name, field_info in fields.items():
            value = field_info.get("/V")
            form_data[field_name] = value

        return form_data

    def read_image_fields(self, docs: UploadFile) -> dict:

        form_data = {}

        # Read image
        file_bytes = np.frombuffer(docs.file.read(), np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        # -------- Image preprocessing --------
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Improve contrast
        gray = cv2.equalizeHist(gray)

        # Reduce noise
        blur = cv2.GaussianBlur(gray, (3, 3), 0)

        # Adaptive threshold
        thresh = cv2.adaptiveThreshold(
            blur,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11,
            2
        )

        # -------- OCR --------
        results = self.reader.readtext(
            thresh,
            detail=0,
            paragraph=True,
            contrast_ths=0.05,
            adjust_contrast=0.7
        )

        # If parsing key:value fails, return raw text
        if not results:
            return {"text": ""}

        # Convert to dictionary
        for line in results:
            if ":" in line:
                key, value = line.split(":", 1)
                form_data[key.strip()] = value.strip()

        # fallback: return full text
        if not form_data:
            form_data["text"] = " ".join(results)

        return form_data
