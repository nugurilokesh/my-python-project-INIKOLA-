import os, pdfplumber
from flask import Flask, request, render_template_string
from dotenv import load_dotenv

# --- Modern Imports ---
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

app = Flask(__name__)

def get_text(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += (page.extract_text() or "") + "\n"
    return text

@app.route("/", methods=["GET", "POST"])
def index():
    error_msg = ""
    result = ""
    
    if request.method == "POST":
        try:
            # 1. Get the API Key safely
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key:
                raise ValueError("API Key not found! Check your .env file.")

            # 2. Read Files
            if 'jd' not in request.files or 'resume' not in request.files:
                raise ValueError("Please upload both files.")
                
            jd_text = get_text(request.files['jd'])
            resume_text = get_text(request.files['resume'])

            # 3. Setup AI (Inside the function to prevent startup crashes)
            model = ChatGroq(model="llama-3.1-8b-instant", api_key=api_key)
            
            prompt = PromptTemplate(
                input_variables=["jd", "resume"],
                template="JD: {jd}\nResume: {resume}\n\nTask: Compare these. List 3 key missing skills and suggest improvements."
            )
            
            # 4. Run Analysis
            chain = prompt | model | StrOutputParser()
            result = chain.invoke({"jd": jd_text, "resume": resume_text})
            result = result.replace("\n", "<br>") # Format for HTML

        except Exception as e:
            error_msg = str(e)

    # Simple HTML Interface
    return f"""
    <body style="font-family: sans-serif; padding: 40px; max-width: 800px; margin: auto;">
        <h1>🚀 Resume Verifier (Port 5003)</h1>
        
        {f'<div style="color: red; background: #ffe6e6; padding: 10px; border: 1px solid red;"><b>Error:</b> {error_msg}</div><br>' if error_msg else ''}
        
        {f'<div style="background: #e6fffa; padding: 20px; border: 1px solid green;"><h3>Analysis Result:</h3>{result}</div><br><a href="/">Start Over</a>' if result else ''}

        {'' if result else '''
        <form method="post" enctype="multipart/form-data" style="background: #f9f9f9; padding: 20px; border-radius: 8px;">
            <p><b>1. Job Description (PDF):</b> <input type="file" name="jd" required></p>
            <p><b>2. Resume (PDF):</b> <input type="file" name="resume" required></p>
            <button type="submit" style="background: black; color: white; padding: 10px 20px; cursor: pointer;">Analyze Resume</button>
        </form>
        '''}
    </body>
    """

if __name__ == "__main__":
    print("--- SERVER STARTING ON PORT 5003 ---")
    app.run(debug=True, port=5003)