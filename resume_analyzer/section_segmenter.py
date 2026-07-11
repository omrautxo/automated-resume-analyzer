import re


class SectionSegmenter:
    SECTION_ALIASES = {
        "summary": {
            "summary",
            "professional summary",
            "profile",
            "career profile",
            "career objective",
            "objective",
            "about me",
        },
        "skills": {
            "skills",
            "technical skills",
            "core skills",
            "key skills",
            "core competencies",
            "technologies",
            "tools and technologies",
        },
        "education": {
            "education",
            "academic background",
            "academic qualifications",
            "educational qualifications",
            "qualifications",
        },
        "experience": {
            "experience",
            "work experience",
            "professional experience",
            "employment history",
            "work history",
            "internship experience",
            "internships",
        },
        "projects": {
            "projects",
            "academic projects",
            "personal projects",
            "key projects",
            "project experience",
        },
        "certifications": {
            "certifications",
            "certificates",
            "courses",
            "licenses and certifications",
        },
        "achievements": {
            "achievements",
            "awards",
            "awards and achievements",
            "honors",
        },
        "languages": {
            "languages",
            "language proficiency",
        },
        "interests": {
            "interests",
            "hobbies",
            "extracurricular activities",
        },
    }

    @classmethod
    def segment_sections(cls, text: str) -> dict:
        """
        Split cleaned resume text into logical sections.
        """

        sections = {
            "header": [],
            "summary": [],
            "skills": [],
            "education": [],
            "experience": [],
            "projects": [],
            "certifications": [],
            "achievements": [],
            "languages": [],
            "interests": [],
        }

        current_section = "header"

        for line in text.splitlines():
            stripped_line = line.strip()

            if not stripped_line:
                continue

            detected_section = cls.detect_section_heading(stripped_line)

            if detected_section:
                current_section = detected_section
                continue

            sections[current_section].append(stripped_line)

        return {
            section_name: "\n".join(section_lines).strip()
            for section_name, section_lines in sections.items()
        }

    @classmethod
    def detect_section_heading(cls, line: str) -> str | None:
        """
        Check whether a line is a known resume section heading.
        """

        normalized_line = cls.normalize_heading(line)

        if not normalized_line:
            return None

        if len(normalized_line.split()) > 5:
            return None

        for section_name, aliases in cls.SECTION_ALIASES.items():
            if normalized_line in aliases:
                return section_name

        return None

    @staticmethod
    def normalize_heading(line: str) -> str:
        """
        Normalize possible section headings.
        """

        line = line.strip().lower()

        line = re.sub(
            r"^[^a-z0-9]+|[^a-z0-9]+$",
            "",
            line,
        )

        line = re.sub(r"\s+", " ", line)

        return line