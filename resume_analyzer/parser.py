from pathlib import Path

from docx import Document
from pdfminer.high_level import extract_text

from resume_analyzer.contact_extractor import ContactExtractor
from resume_analyzer.entity_extractor import EntityExtractor
from resume_analyzer.job_matcher import JobMatcher
from resume_analyzer.section_segmenter import SectionSegmenter
from resume_analyzer.skill_extractor import SkillExtractor
from resume_analyzer.structure_extractor import StructureExtractor
from resume_analyzer.text_cleaner import TextCleaner


class ResumeParser:
    def __init__(self):
        """
        Initialize all parser components.
        """

        project_root = Path(
            __file__
        ).resolve().parents[1]

        self.skill_extractor = SkillExtractor(
            skills_file=str(
                project_root
                / "data"
                / "skills.json"
            )
        )

        self.entity_extractor = EntityExtractor(
            model_name="en_core_web_sm",
            custom_model_path=(
                project_root
                / "training"
                / "output"
                / "resume_ner_model"
            ),
        )

        self.structure_extractor = (
            StructureExtractor()
        )

        self.job_matcher = JobMatcher(
            skill_extractor=self.skill_extractor
        )

    def extract_text(
        self,
        file_path: str,
    ) -> str:
        """
        Extract text from a PDF or DOCX resume.
        """

        path = Path(
            file_path
        )

        if not path.exists():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        extension = path.suffix.lower()

        if extension == ".pdf":
            return self._extract_pdf(
                path
            )

        if extension == ".docx":
            return self._extract_docx(
                path
            )

        raise ValueError(
            "Unsupported file format. "
            "Only PDF and DOCX files are supported."
        )

    def _extract_pdf(
        self,
        path: Path,
    ) -> str:
        """
        Extract text from a PDF file.
        """

        text = extract_text(
            str(path)
        )

        if not text or not text.strip():
            raise ValueError(
                "No text could be extracted from the PDF. "
                "The PDF may be scanned or image-based."
            )

        return text

    def _extract_docx(
        self,
        path: Path,
    ) -> str:
        """
        Extract paragraphs and tables from a DOCX file.
        """

        document = Document(
            str(path)
        )

        extracted_content = []

        for paragraph in document.paragraphs:
            paragraph_text = (
                paragraph.text.strip()
            )

            if paragraph_text:
                extracted_content.append(
                    paragraph_text
                )

        for table in document.tables:
            for row in table.rows:
                row_content = []

                for cell in row.cells:
                    cell_text = (
                        cell.text.strip()
                    )

                    if cell_text:
                        row_content.append(
                            cell_text
                        )

                if row_content:
                    extracted_content.append(
                        " | ".join(
                            row_content
                        )
                    )

        text = "\n".join(
            extracted_content
        )

        if not text.strip():
            raise ValueError(
                "No text could be extracted "
                "from the DOCX file."
            )

        return text

    def parse_file(
        self,
        file_path: str,
        job_description: str | None = None,
    ) -> dict:
        """
        Parse a resume into structured ATS JSON.

        A job description can optionally be supplied
        to calculate an ATS compatibility score.
        """

        path = Path(
            file_path
        )

        raw_text = self.extract_text(
            file_path
        )

        cleaned_text = TextCleaner.clean_text(
            raw_text
        )

        sections = (
            SectionSegmenter.segment_sections(
                cleaned_text
            )
        )

        candidate = (
            ContactExtractor.extract_contact_info(
                header_text=sections.get(
                    "header",
                    "",
                ),
                full_text=cleaned_text,
            )
        )

        skills = (
            self.skill_extractor.extract_skills(
                cleaned_text
            )
        )

        entities = (
            self.entity_extractor.extract_entities(
                full_text=cleaned_text,
                sections=sections,
                candidate_name=candidate.get(
                    "name"
                ),
            )
        )

        structured_data = (
            self.structure_extractor
            .extract_structured_data(
                sections
            )
        )

        job_match = None

        if (
            job_description
            and job_description.strip()
        ):
            job_match = self.job_matcher.match(
                resume_text=cleaned_text,
                job_description=job_description,
                structured_data=structured_data,
            )

        return {
            "metadata": {
                "source_file": path.name,
                "file_type": (
                    path.suffix
                    .lower()
                    .replace(".", "")
                ),
                "ner_model": entities.get(
                    "ner_model"
                ),
                "custom_ner_active": (
                    entities.get(
                        "custom_model_active",
                        False,
                    )
                ),
            },
            "candidate": candidate,
            "entities": entities,
            "skills": skills,
            "structured_data": structured_data,
            "job_match": job_match,
            "sections": sections,
            "raw_text": raw_text,
            "cleaned_text": cleaned_text,
        }