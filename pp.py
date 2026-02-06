import os
from flask import Flask, request, render_template, redirect
import pdfplumber

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure the upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def extract_text_from_pdf(pdf_path):
    full_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            # extract_text() preserves basic layout
            text = page.extract_text()
            if text:
                full_text += text + "\n"
    return full_text

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            return "No file part"
        file = request.files['file']
        if file.filename == '':
            return "No selected file"
        
        if file and file.filename.endswith('.pdf'):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(file_path)
            
            # Extract the text
            extracted_text = extract_text_from_pdf(file_path)
            
            # Clean up: remove the file after processing
            os.remove(file_path)
            
            return f"<h1>Resume Content:</h1><pre>{extracted_text}</pre>"
            
    return '''
    <!doctype html>
    <title>Upload Resume</title>
    <h1>Upload a PDF Resume</h1>
    <form method=post enctype=multipart/form-data>
      <input type=file name=file>
      <input type=submit value=Upload>
    </form>
    '''

if __name__ == '__main__':
    app.run(debug=True)
