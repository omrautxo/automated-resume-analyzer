from pathlib import Path

from fastapi.testclient import TestClient

from api import app


client = TestClient(app)

SAMPLE_RESUME_PATH = Path(
    "data/sample_resumes/om_resume.pdf"
)


def test_frontend_endpoint():
    """
    Ensure the frontend page is available.
    """

    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Automated Resume Analyzer" in response.text


def test_api_information_endpoint():
    """
    Ensure API information is available.
    """

    response = client.get("/api")

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == (
        "Automated Resume Analyzer API is running."
    )

    assert data["documentation"] == "/docs"
    assert data["frontend"] == "/"


def test_health_endpoint():
    """
    Ensure the API health endpoint works.
    """

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy",
        "service": "Automated Resume Analyzer",
    }


def test_parse_resume_endpoint():
    """
    Ensure a valid PDF resume is parsed successfully.
    """

    assert SAMPLE_RESUME_PATH.exists(), (
        f"Sample resume not found: {SAMPLE_RESUME_PATH}"
    )

    with SAMPLE_RESUME_PATH.open("rb") as resume_file:
        response = client.post(
            "/parse-resume",
            files={
                "file": (
                    SAMPLE_RESUME_PATH.name,
                    resume_file,
                    "application/pdf",
                )
            },
        )

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["success"] is True

    assert response_data["message"] == (
        "Resume parsed successfully."
    )

    parsed_data = response_data["data"]

    assert parsed_data["candidate"]["name"] == (
        "Rahul Sharma"
    )

    assert parsed_data["candidate"]["email"] == (
        "rahul.sharma@example.com"
    )

    assert parsed_data["metadata"]["original_filename"] == (
        "om_resume.pdf"
    )

    assert parsed_data["metadata"][
        "uploaded_file_size_bytes"
    ] > 0

    assert "Python" in parsed_data["skills"]["all_skills"]

    assert "structured_data" in parsed_data
    assert "entities" in parsed_data


def test_reject_unsupported_file():
    """
    Ensure unsupported file types are rejected.
    """

    response = client.post(
        "/parse-resume",
        files={
            "file": (
                "resume.txt",
                b"This is a plain text file.",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Unsupported file format. "
        "Only PDF and DOCX files are supported."
    )


def test_reject_empty_pdf():
    """
    Ensure empty PDF uploads are rejected.
    """

    response = client.post(
        "/parse-resume",
        files={
            "file": (
                "empty.pdf",
                b"",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "The uploaded file is empty."
    )