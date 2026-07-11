# Automated Resume Analyzer for Job Portals

An Applicant Tracking System resume parser built with Python, NLP, spaCy, regular expressions, PDF/DOCX extraction, and FastAPI.

The application accepts resumes in PDF or DOCX format and converts unstructured resume content into structured JSON that can be used by recruitment platforms, job portals, and applicant tracking systems.

## Features

* PDF resume extraction using `pdfminer.six`
* DOCX extraction using `python-docx`
* Paragraph and table extraction from Word documents
* Unicode and whitespace normalization
* Bullet-point cleaning
* Page-number removal
* Duplicate-line removal
* Resume section segmentation
* Candidate name extraction
* Email extraction
* Phone-number normalization
* LinkedIn URL extraction
* GitHub URL extraction
* Portfolio website extraction
* Skill extraction using a custom skill ontology
* Skill alias normalization
* Skills grouped by category
* spaCy Named Entity Recognition
* Organization extraction
* University and institution extraction
* Degree extraction
* Location extraction
* Structured education records
* Structured work-experience records
* Structured project records
* Certification and achievement extraction
* JSON output
* FastAPI upload endpoint
* Swagger UI documentation
* Automated tests using pytest

## Technologies Used

* Python
* FastAPI
* spaCy
* pdfminer.six
* python-docx
* phonenumbers
* Regular Expressions
* JSON
* pytest
* Uvicorn

## Project Structure

```text
Automated-Resume-Analyzer
│
├── resume_analyzer
│   ├── __init__.py
│   ├── parser.py
│   ├── text_cleaner.py
│   ├── section_segmenter.py
│   ├── contact_extractor.py
│   ├── skill_extractor.py
│   ├── entity_extractor.py
│   └── structure_extractor.py
│
├── data
│   ├── skills.json
│   └── sample_resumes
│       └── om_resume.pdf
│
├── tests
│   ├── test_parser.py
│   └── test_api.py
│
├── uploads
├── output
├── api.py
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

### 1. Clone or open the project

```powershell
cd C:\Users\Oraut\Automated-Resume-Analyzer
```

### 2. Create a virtual environment

```powershell
python -m venv venv
```

### 3. Activate the virtual environment

```powershell
venv\Scripts\activate
```

### 4. Upgrade pip

```powershell
python -m pip install --upgrade pip
```

### 5. Install dependencies

```powershell
pip install -r requirements.txt
```

### 6. Download the spaCy English model

```powershell
python -m spacy download en_core_web_sm
```

## Command-Line Usage

Place a PDF or DOCX resume inside:

```text
data\sample_resumes
```

Run the parser:

```powershell
python main.py "data\sample_resumes\om_resume.pdf"
```

To select a different JSON output path:

```powershell
python main.py "data\sample_resumes\om_resume.pdf" --output output\rahul_resume.json
```

The parsed result is saved as JSON inside the `output` folder.

## Starting the FastAPI Server

Run:

```powershell
uvicorn api:app --reload
```

The API will run at:

```text
http://127.0.0.1:8000
```

Swagger documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### Root endpoint

```http
GET /
```

Returns API information and supported formats.

### Health check

```http
GET /health
```

Example response:

```json
{
  "status": "healthy",
  "service": "Automated Resume Analyzer"
}
```

### Parse resume

```http
POST /parse-resume
```

Upload a PDF or DOCX resume using the `file` form field.

Example successful response:

```json
{
  "success": true,
  "message": "Resume parsed successfully.",
  "data": {
    "metadata": {
      "source_file": "temporary_resume.pdf",
      "file_type": "pdf",
      "original_filename": "resume.pdf",
      "uploaded_file_size_bytes": 18372
    },
    "candidate": {
      "name": "Rahul Sharma",
      "email": "rahul.sharma@example.com",
      "phone": "+919876543210",
      "linkedin": "https://linkedin.com/in/rahul-sharma-ai",
      "github": "https://github.com/rahulsharma",
      "portfolio": "https://rahulsharma.dev"
    },
    "skills": {
      "all_skills": [
        "Python",
        "FastAPI",
        "Machine Learning"
      ],
      "skills_by_category": {
        "programming_languages": [
          "Python"
        ],
        "machine_learning": [
          "Machine Learning"
        ],
        "web_and_api": [
          "FastAPI"
        ]
      }
    }
  }
}
```

## Running Automated Tests

Make sure the virtual environment is activated.

Run all tests:

```powershell
pytest -v
```

Run only parser tests:

```powershell
pytest tests\test_parser.py -v
```

Run only API tests:

```powershell
pytest tests\test_api.py -v
```

A successful test run should show all tests as `PASSED`.

## Output Structure

The main JSON response contains:

```json
{
  "metadata": {},
  "candidate": {},
  "entities": {},
  "skills": {},
  "structured_data": {
    "summary": "",
    "education": [],
    "experience": [],
    "projects": [],
    "certifications": [],
    "achievements": [],
    "languages": [],
    "interests": []
  },
  "sections": {},
  "raw_text": "",
  "cleaned_text": ""
}
```

## Section Segmentation Logic

The parser recognizes common resume heading variations, including:

* Summary
* Professional Summary
* Profile
* Career Objective
* Technical Skills
* Core Competencies
* Education
* Academic Qualifications
* Experience
* Work History
* Employment History
* Projects
* Academic Projects
* Certifications
* Achievements
* Languages
* Interests

Each heading is normalized and mapped to a standard section name.

## Skill Extraction Logic

Skills are stored in `data/skills.json`.

Each canonical skill can contain multiple aliases.

Example:

```json
{
  "FastAPI": [
    "fastapi",
    "fast api"
  ],
  "scikit-learn": [
    "scikit-learn",
    "scikit learn",
    "sklearn"
  ]
}
```

The parser searches for complete skill terms and returns canonical names to avoid duplicate variations.

## Named Entity Recognition

The project uses the spaCy `en_core_web_sm` model to detect:

* People
* Organizations
* Locations

Regex and keyword rules are also used for:

* Degree titles
* Universities
* Colleges
* Institutes
* Academies

## Limitations

* Scanned or image-only PDFs require OCR and are not currently supported.
* Multi-column PDF layouts may produce text in an incorrect reading order.
* spaCy is a general English model and may occasionally misclassify resume-specific entities.
* Resume formats vary significantly, so some unusual layouts may require additional rules.
* Skill extraction depends on entries available in `data/skills.json`.

## Future Improvements

* OCR support using Tesseract
* Transformer-based resume NER
* Job-description matching
* Candidate ranking
* ATS compatibility score
* Missing-skill recommendations
* Database integration
* Frontend upload dashboard
* Resume batch processing
* Docker deployment
* Cloud deployment

## Author

Om Nilesh Raut

B.Tech in Artificial Intelligence and Machine Learning
Universal SkillTech University, Mumbai
