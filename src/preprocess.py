from pypdf import PdfReader
import os

def pdf_to_text(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def preprocess_folder(input_folder, output_folder):
    os.makedirs(output_folder, exist_ok=True)
    for filename in os.listdir(input_folder):
        if filename.endswith(".pdf"):
            text = pdf_to_text(os.path.join(input_folder, filename))
            with open(os.path.join(output_folder, filename.replace(".pdf", ".txt")), "w", encoding="utf-8") as f:
                f.write(text)
