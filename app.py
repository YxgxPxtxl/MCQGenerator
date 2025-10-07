import os
import spacy
import google.generativeai as genai
from flask import Flask, request, render_template
from PyPDF2 import PdfReader
import docx

# --- Basic Flask App Setup ---
app = Flask(__name__)

# --- Load spaCy Model ---
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Downloading spaCy model...")
    from spacy.cli import download
    download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

# --- Configure Google Gemini API ---
# IMPORTANT: Replace "YOUR_API_KEY" with your actual key.
genai.configure(api_key="AIzaSyBNxX49vF11zOlaszJ93gq1ocv73wFuvcw")

# --- Helper Functions to Process Files (No change from before) ---
def process_pdf(file_stream):
    text = ""
    try:
        pdf_reader = PdfReader(file_stream)
        for page in pdf_reader.pages:
            text += page.extract_text() or ""
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text

def process_docx(file_stream):
    text = ""
    try:
        doc = docx.Document(file_stream)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error reading DOCX: {e}")
    return text

# --- NEW: NLP Pipeline to Extract Key Information ---
def run_nlp_pipeline(text, max_sentences=15):
    """
    Uses spaCy to extract the most significant sentences from the text
    to use as context for the AI.
    """
    doc = nlp(text)
    # Score sentences based on the frequency of non-stopword nouns and verbs
    stopwords = nlp.Defaults.stop_words
    word_frequencies = {}
    for word in doc:
        if word.text.lower() not in stopwords and word.pos_ in ["NOUN", "PROPN", "VERB"]:
            if word.text not in word_frequencies.keys():
                word_frequencies[word.text] = 1
            else:
                word_frequencies[word.text] += 1
    
    max_frequency = max(word_frequencies.values()) if word_frequencies else 0

    for word in word_frequencies.keys():
        word_frequencies[word] = (word_frequencies[word]/max_frequency)

    sentence_scores = {}
    for sent in doc.sents:
        for word in sent:
            if word.text in word_frequencies.keys():
                if sent not in sentence_scores.keys():
                    sentence_scores[sent] = word_frequencies[word.text]
                else:
                    sentence_scores[sent] += word_frequencies[word.text]

    # Select the top 'max_sentences' as the key context
    from heapq import nlargest
    summarized_sentences = nlargest(max_sentences, sentence_scores, key=sentence_scores.get)
    key_context = " ".join([sent.text for sent in summarized_sentences])
    return key_context

# --- UPDATED: AI Function to Generate MCQs with Difficulty ---
def generate_mcqs_with_difficulty(context, num_questions):
    """Generates MCQs with difficulty levels using the Gemini model."""
    if not context.strip():
        return []

    model = genai.GenerativeModel('gemini-pro-latest')
    # New, more detailed prompt asking for difficulty levels
    prompt = f"""
    You are an expert educator creating a quiz. Based on the following key context from a document, generate exactly {num_questions} multiple-choice questions.

    For each question, you must:
    1.  Categorize its difficulty as **Easy**, **Medium**, or **Hard**.
    2.  Provide four answer options (A, B, C, D).
    3.  Clearly indicate the correct answer.

    Format the output strictly as follows for each question:
    
    Difficulty: [Easy/Medium/Hard]
    Q: [Your Question Here]
    A. [Option A]
    B. [Option B]
    C. [Option C]
    D. [Option D]
    Answer: [Correct Option Letter]
    
    ---
    
    Here is the key context to use:
    {context}
    """

    try:
        response = model.generate_content(prompt)

        # --- ADD THIS DEBUG CODE ---
        print("--- RAW API RESPONSE ---")
        print(response.text)
        print("--- END RAW API RESPONSE ---")
        # -------------------------

        return parse_gemini_response_with_difficulty(response.text)
    except Exception as e:
        print(f"Error generating content with Gemini: {e}")
        return []
# --- UPDATED: Parsing function for the new format ---
def parse_gemini_response_with_difficulty(response_text):
    """Parses the formatted text from Gemini into a list of MCQ dictionaries including difficulty."""
    mcqs = []
    question_blocks = response_text.strip().split('---')

    for block in question_blocks:
        if not block.strip():
            continue

        lines = [line.strip() for line in block.strip().split('\n') if line.strip()]
        try:
            difficulty = next(line for line in lines if line.startswith('Difficulty:')).replace('Difficulty:', '').strip()
            question = next(line for line in lines if line.startswith('Q:')).replace('Q:', '').strip()
            
            options_from_block = [line for line in lines if line.startswith(('A.', 'B.', 'C.', 'D.'))]
            parsed_options = [opt.split('. ', 1)[1] for opt in options_from_block]

            answer_line = next(line for line in lines if line.startswith('Answer:'))
            answer_letter = answer_line.replace('Answer:', '').strip()

            correct_answer_text = ""
            for opt_line in options_from_block:
                if opt_line.startswith(answer_letter + "."):
                    correct_answer_text = opt_line.split(". ", 1)[1]
                    break

            mcqs.append({
                "difficulty": difficulty,
                "question": question,
                "options": parsed_options,
                "answer": correct_answer_text
            })
        except (IndexError, StopIteration) as e:
            print(f"Skipping malformed block: {block}\nError: {e}")
            continue
            
    return mcqs

# --- Flask Routes ---
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        files = request.files.getlist('files[]')
        num_questions = int(request.form.get('num_questions', 5))
        
        full_text = ""
        if not files:
            return "No files uploaded!", 400

        for file in files:
            filename = file.filename
            if filename.endswith('.pdf'):
                full_text += process_pdf(file.stream)
            elif filename.endswith('.txt'):
                full_text += file.stream.read().decode('utf-8', errors='ignore')
            elif filename.endswith('.docx'):
                full_text += process_docx(file.stream)
        
        # 1. Run the NLP pipeline first
        key_context = run_nlp_pipeline(full_text)
        
        # 2. Generate questions based on the key context
        mcqs_data = generate_mcqs_with_difficulty(key_context, num_questions)
        
        mcqs_with_index = list(enumerate(mcqs_data))
        
        return render_template('mcqs.html', mcqs_with_index=mcqs_with_index)

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)