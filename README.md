# AI-Powered MCQ Generator

This project is a web application that automatically generates multiple-choice questions (MCQs) from uploaded documents. It uses a hybrid AI approach, combining a local NLP pipeline with Google's powerful Gemini generative model to create high-quality, categorized quizzes.



## Features

* **Multi-Format Document Upload:** Supports `.pdf`, `.txt`, and `.docx` files.
* **Intelligent Summarization:** A `spaCy` NLP pipeline analyzes the text to extract the most important concepts before generation.
* **Generative AI:** Uses the Google Gemini API to create creative and relevant questions.
* **Categorized Difficulty:** Automatically categorizes each question as **Easy**, **Medium**, or **Hard**.
* **Web-Based Interface:** A clean and simple UI built with Flask and Bootstrap for easy interaction.

---

## Tech Stack ⚙️

* **Backend & NLP:**
    * **Python:** Core language for application logic.
    * **Flask:** Lightweight web framework for the server and API handling.
    * **spaCy:** NLP library for the extractive summarization pipeline.
    * **Google Gemini API:** Generative AI for question, option, and difficulty creation.
* **Frontend (UI):**
    * **HTML5 & CSS3:** For structuring and styling the user interface.
    * **Bootstrap 5:** For a responsive and modern design.
* **Document Processing:**
    * **PyPDF2 & python-docx:** Libraries for text extraction from PDF and Word files.

---

## System Workflow

1.  **User Upload:** The user uploads a document and selects the number of questions via the Flask frontend.
2.  **Text Extraction:** The backend extracts all text from the uploaded file into a single corpus.
3.  **NLP Summarization:** The `spaCy` pipeline processes the text and creates a concise summary of the key concepts.
4.  **Gemini API Call:** This summary is sent to the Google Gemini API with a detailed prompt to generate MCQs of varying difficulty.
5.  **Display Results:** The structured response from the API is parsed and dynamically rendered on the results page.

---

## Setup and Installation

Follow these steps to get the project running on your local machine.

### 1. Prerequisites
* Python 3.9+
* pip (Python package installer)

### 2. Clone the Repository
```bash
git clone <your-repository-url>
cd <repository-name>
