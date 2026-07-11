from pathlib import Path

import pytest

from resume_analyzer import ResumeParser
from resume_analyzer.contact_extractor import ContactExtractor
from resume_analyzer.section_segmenter import SectionSegmenter
from resume_analyzer.skill_extractor import SkillExtractor
from resume_analyzer.text_cleaner import TextCleaner


SAMPLE_RESUME_PATH = Path(
    "data/sample_resumes/om_resume.pdf"
)


@pytest.fixture(scope="module")
def parser() -> ResumeParser:
    """
    Create one ResumeParser instance for all parser tests.
    """

    return ResumeParser()


def test_sample_resume_exists():
    """
    Confirm that the sample PDF is available.
    """

    assert SAMPLE_RESUME_PATH.exists(), (
        f"Sample resume not found: {SAMPLE_RESUME_PATH}"
    )


def test_text_cleaner_removes_page_numbers():
    """
    Ensure standalone page numbers are removed.
    """

    raw_text = """
    RAHUL SHARMA
    Page 1
    Python Developer
    2 of 2
    """

    cleaned_text = TextCleaner.clean_text(
        raw_text
    )

    assert "Page 1" not in cleaned_text
    assert "2 of 2" not in cleaned_text
    assert "RAHUL SHARMA" in cleaned_text
    assert "Python Developer" in cleaned_text


def test_text_cleaner_normalizes_bullets():
    """
    Ensure PDF bullet symbols are converted into hyphens.
    """

    raw_text = """
    l Built a machine learning model.
    • Created a FastAPI endpoint.
    """

    cleaned_text = TextCleaner.clean_text(
        raw_text
    )

    assert "- Built a machine learning model." in cleaned_text
    assert "- Created a FastAPI endpoint." in cleaned_text


def test_section_segmentation():
    """
    Ensure standard resume sections are detected.
    """

    sample_text = """
    RAHUL SHARMA
    rahul@example.com

    PROFESSIONAL SUMMARY
    Machine learning student.

    TECHNICAL SKILLS
    Python, FastAPI, SQL

    EDUCATION
    B.Tech in Artificial Intelligence

    EXPERIENCE
    Machine Learning Intern - ABC Technologies

    PROJECTS
    Automated Resume Analyzer
    """

    sections = SectionSegmenter.segment_sections(
        sample_text
    )

    assert "RAHUL SHARMA" in sections["header"]
    assert "Machine learning student." in sections["summary"]
    assert "Python" in sections["skills"]
    assert "B.Tech" in sections["education"]
    assert "ABC Technologies" in sections["experience"]
    assert "Automated Resume Analyzer" in sections["projects"]


def test_email_extraction():
    """
    Ensure email extraction works.
    """

    email = ContactExtractor.extract_email(
        "Contact me at rahul.sharma@example.com"
    )

    assert email == "rahul.sharma@example.com"


def test_phone_extraction():
    """
    Ensure Indian phone numbers are normalized to E.164.
    """

    phone = ContactExtractor.extract_phone(
        "Phone: +91 98765 43210"
    )

    assert phone == "+919876543210"


def test_linkedin_extraction():
    """
    Ensure LinkedIn URLs are normalized.
    """

    linkedin = ContactExtractor.extract_linkedin(
        "linkedin.com/in/rahul-sharma-ai"
    )

    assert linkedin == (
        "https://linkedin.com/in/rahul-sharma-ai"
    )


def test_github_extraction():
    """
    Ensure GitHub URLs are normalized.
    """

    github = ContactExtractor.extract_github(
        "github.com/rahulsharma"
    )

    assert github == "https://github.com/rahulsharma"


def test_portfolio_does_not_use_email_username():
    """
    Ensure the email username is not mistaken for a website.
    """

    text = (
        "rahul.sharma@example.com | "
        "github.com/rahulsharma | "
        "rahulsharma.dev"
    )

    portfolio = ContactExtractor.extract_portfolio(
        text=text,
        email="rahul.sharma@example.com",
    )

    assert portfolio == "https://rahulsharma.dev"


def test_skill_extraction():
    """
    Ensure canonical skills and aliases are detected.
    """

    skill_extractor = SkillExtractor(
        skills_file="data/skills.json"
    )

    result = skill_extractor.extract_skills(
        """
        Experienced with Python, Fast API, machine learning,
        scikit learn, GitHub, Docker and problem-solving.
        """
    )

    extracted_skills = result["all_skills"]

    assert "Python" in extracted_skills
    assert "FastAPI" in extracted_skills
    assert "Machine Learning" in extracted_skills
    assert "scikit-learn" in extracted_skills
    assert "GitHub" in extracted_skills
    assert "Docker" in extracted_skills
    assert "Problem Solving" in extracted_skills


def test_unsupported_file_format(parser: ResumeParser):
    """
    Ensure unsupported files raise a ValueError.
    """

    invalid_file = Path(
        "data/sample_resumes/invalid_resume.txt"
    )

    invalid_file.write_text(
        "This is not a supported resume format.",
        encoding="utf-8",
    )

    try:
        with pytest.raises(
            ValueError,
            match="Unsupported file format",
        ):
            parser.parse_file(
                str(invalid_file)
            )
    finally:
        if invalid_file.exists():
            invalid_file.unlink()


def test_missing_file(parser: ResumeParser):
    """
    Ensure missing files raise FileNotFoundError.
    """

    with pytest.raises(
        FileNotFoundError,
    ):
        parser.parse_file(
            "data/sample_resumes/missing_resume.pdf"
        )


def test_complete_sample_resume_parsing(
    parser: ResumeParser,
):
    """
    Test the complete parsing pipeline using the sample PDF.
    """

    result = parser.parse_file(
        str(SAMPLE_RESUME_PATH)
    )

    assert result["metadata"]["file_type"] == "pdf"

    assert result["candidate"]["name"] == "Rahul Sharma"

    assert result["candidate"]["email"] == (
        "rahul.sharma@example.com"
    )

    assert result["candidate"]["phone"] == (
        "+919876543210"
    )

    assert result["candidate"]["portfolio"] == (
        "https://rahulsharma.dev"
    )

    assert "Python" in result["skills"]["all_skills"]
    assert "FastAPI" in result["skills"]["all_skills"]
    assert "Machine Learning" in result["skills"]["all_skills"]

    assert result["sections"]["summary"]
    assert result["sections"]["education"]
    assert result["sections"]["experience"]
    assert result["sections"]["projects"]

    assert "structured_data" in result
    assert "education" in result["structured_data"]
    assert "experience" in result["structured_data"]
    assert "projects" in result["structured_data"]

    assert "entities" in result
    assert result["entities"]["candidate_name"] == (
        "Rahul Sharma"
    )