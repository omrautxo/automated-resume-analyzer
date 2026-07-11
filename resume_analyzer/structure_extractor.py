import re
from typing import Dict, List, Optional


class StructureExtractor:
    DATE_PATTERN = re.compile(
        r"\b("
        r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|"
        r"May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|"
        r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
        r"\s+\d{4}"
        r"\s*(?:-|–|—|to)\s*"
        r"(?:Present|Current|"
        r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|"
        r"May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|"
        r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
        r"\s+\d{4})"
        r"|"
        r"\d{4}\s*(?:-|–|—|to)\s*(?:Present|Current|\d{4})"
        r")\b",
        re.IGNORECASE,
    )

    DEGREE_KEYWORDS = {
        "b.tech",
        "btech",
        "b.e",
        "be",
        "bachelor",
        "m.tech",
        "mtech",
        "m.e",
        "master",
        "mba",
        "bca",
        "mca",
        "b.sc",
        "m.sc",
        "diploma",
        "ph.d",
        "phd",
    }

    INSTITUTION_KEYWORDS = {
        "university",
        "college",
        "institute",
        "school",
        "academy",
        "polytechnic",
    }

    LOCATION_PATTERN = re.compile(
        r"^[A-Za-zÀ-ÿ .'-]+,\s*[A-Za-zÀ-ÿ .'-]+$"
    )

    def extract_structured_data(
        self,
        sections: Dict[str, str],
    ) -> Dict[str, object]:
        """
        Convert segmented resume sections into structured records.
        """

        return {
            "summary": sections.get("summary", "").strip(),
            "education": self.extract_education(
                sections.get("education", "")
            ),
            "experience": self.extract_experience(
                sections.get("experience", "")
            ),
            "projects": self.extract_projects(
                sections.get("projects", "")
            ),
            "certifications": self.extract_simple_list(
                sections.get("certifications", "")
            ),
            "achievements": self.extract_simple_list(
                sections.get("achievements", "")
            ),
            "languages": self.extract_simple_list(
                sections.get("languages", "")
            ),
            "interests": self.extract_simple_list(
                sections.get("interests", "")
            ),
        }

    def extract_education(
        self,
        education_text: str,
    ) -> List[Dict[str, object]]:
        """
        Extract structured education records.
        """

        if not education_text.strip():
            return []

        lines = self._prepare_lines(education_text)

        records = []
        current_record = self._empty_education_record()

        for line in lines:
            lower_line = line.casefold()

            if self._looks_like_degree(lower_line):
                if self._education_record_has_content(current_record):
                    records.append(current_record)
                    current_record = self._empty_education_record()

                current_record["degree"] = line
                continue

            if self._looks_like_institution(lower_line):
                current_record["institution"] = line
                continue

            date_value = self.extract_date(line)

            if date_value:
                current_record["dates"] = date_value
                continue

            current_record["details"].append(
                self._remove_bullet(line)
            )

        if self._education_record_has_content(current_record):
            records.append(current_record)

        return self._clean_education_records(records)

    def extract_experience(
        self,
        experience_text: str,
    ) -> List[Dict[str, object]]:
        """
        Extract structured work-experience records.
        """

        if not experience_text.strip():
            return []

        lines = self._prepare_lines(experience_text)

        records = []
        current_record = self._empty_experience_record()

        for line in lines:
            if self._is_bullet(line):
                current_record["description"].append(
                    self._remove_bullet(line)
                )
                continue

            date_value = self.extract_date(line)

            if date_value:
                current_record["dates"] = date_value
                continue

            if self._looks_like_location(line):
                current_record["location"] = line
                continue

            if self._looks_like_job_heading(line):
                if self._experience_record_has_content(current_record):
                    records.append(current_record)
                    current_record = self._empty_experience_record()

                job_title, company = self._split_job_and_company(line)

                current_record["job_title"] = job_title
                current_record["company"] = company
                continue

            current_record["description"].append(
                self._remove_bullet(line)
            )

        if self._experience_record_has_content(current_record):
            records.append(current_record)

        return self._clean_experience_records(records)

    def extract_projects(
        self,
        projects_text: str,
    ) -> List[Dict[str, object]]:
        """
        Extract projects with title and description bullets.
        """

        if not projects_text.strip():
            return []

        lines = self._prepare_lines(projects_text)

        projects = []
        current_project = self._empty_project_record()

        for line in lines:
            if self._is_bullet(line):
                current_project["description"].append(
                    self._remove_bullet(line)
                )
                continue

            if self._looks_like_project_title(line):
                if self._project_record_has_content(current_project):
                    projects.append(current_project)

                current_project = self._empty_project_record()
                current_project["title"] = line
                continue

            current_project["description"].append(
                self._remove_bullet(line)
            )

        if self._project_record_has_content(current_project):
            projects.append(current_project)

        return self._clean_project_records(projects)

    def extract_simple_list(
        self,
        text: str,
    ) -> List[str]:
        """
        Convert a simple section into a clean list.
        """

        if not text.strip():
            return []

        values = []

        for line in self._prepare_lines(text):
            cleaned_line = self._remove_bullet(line)

            if cleaned_line:
                values.append(cleaned_line)

        return self._unique(values)

    def extract_date(
        self,
        line: str,
    ) -> Optional[str]:
        """
        Extract a date range from a line.
        """

        match = self.DATE_PATTERN.search(line)

        if match:
            return re.sub(
                r"\s+",
                " ",
                match.group(0),
            ).strip()

        return None

    def _looks_like_degree(
        self,
        lower_line: str,
    ) -> bool:
        return any(
            keyword in lower_line
            for keyword in self.DEGREE_KEYWORDS
        )

    def _looks_like_institution(
        self,
        lower_line: str,
    ) -> bool:
        return any(
            keyword in lower_line
            for keyword in self.INSTITUTION_KEYWORDS
        )

    def _looks_like_location(
        self,
        line: str,
    ) -> bool:
        if self.extract_date(line):
            return False

        return bool(
            self.LOCATION_PATTERN.fullmatch(line.strip())
        )

    @staticmethod
    def _looks_like_job_heading(
        line: str,
    ) -> bool:
        if line.startswith("-"):
            return False

        if len(line.split()) > 12:
            return False

        separators = [
            " - ",
            " at ",
            " | ",
            " @ ",
        ]

        return any(
            separator in line
            for separator in separators
        )

    @staticmethod
    def _split_job_and_company(
        line: str,
    ) -> tuple[Optional[str], Optional[str]]:
        separators = [
            " - ",
            " at ",
            " | ",
            " @ ",
        ]

        for separator in separators:
            if separator in line:
                left, right = line.split(
                    separator,
                    1,
                )

                return (
                    left.strip() or None,
                    right.strip() or None,
                )

        return line.strip() or None, None

    @staticmethod
    def _looks_like_project_title(
        line: str,
    ) -> bool:
        if line.startswith("-"):
            return False

        if len(line.split()) > 10:
            return False

        if re.search(r"[.!?]$", line):
            return False

        return True

    @staticmethod
    def _prepare_lines(
        text: str,
    ) -> List[str]:
        return [
            re.sub(r"\s+", " ", line).strip()
            for line in text.splitlines()
            if line.strip()
        ]

    @staticmethod
    def _is_bullet(
        line: str,
    ) -> bool:
        return bool(
            re.match(r"^[-•●▪◦*]\s*", line)
        )

    @staticmethod
    def _remove_bullet(
        line: str,
    ) -> str:
        return re.sub(
            r"^[-•●▪◦*]\s*",
            "",
            line,
        ).strip()

    @staticmethod
    def _empty_education_record() -> Dict[str, object]:
        return {
            "degree": None,
            "institution": None,
            "dates": None,
            "details": [],
        }

    @staticmethod
    def _empty_experience_record() -> Dict[str, object]:
        return {
            "job_title": None,
            "company": None,
            "dates": None,
            "location": None,
            "description": [],
        }

    @staticmethod
    def _empty_project_record() -> Dict[str, object]:
        return {
            "title": None,
            "description": [],
        }

    @staticmethod
    def _education_record_has_content(
        record: Dict[str, object],
    ) -> bool:
        return bool(
            record["degree"]
            or record["institution"]
            or record["dates"]
            or record["details"]
        )

    @staticmethod
    def _experience_record_has_content(
        record: Dict[str, object],
    ) -> bool:
        return bool(
            record["job_title"]
            or record["company"]
            or record["dates"]
            or record["location"]
            or record["description"]
        )

    @staticmethod
    def _project_record_has_content(
        record: Dict[str, object],
    ) -> bool:
        return bool(
            record["title"]
            or record["description"]
        )

    def _clean_education_records(
        self,
        records: List[Dict[str, object]],
    ) -> List[Dict[str, object]]:
        cleaned_records = []

        for record in records:
            record["details"] = self._unique(
                record["details"]
            )

            cleaned_records.append(record)

        return cleaned_records

    def _clean_experience_records(
        self,
        records: List[Dict[str, object]],
    ) -> List[Dict[str, object]]:
        cleaned_records = []

        for record in records:
            record["description"] = self._unique(
                record["description"]
            )

            cleaned_records.append(record)

        return cleaned_records

    def _clean_project_records(
        self,
        records: List[Dict[str, object]],
    ) -> List[Dict[str, object]]:
        cleaned_records = []

        for record in records:
            record["description"] = self._unique(
                record["description"]
            )

            cleaned_records.append(record)

        return cleaned_records

    @staticmethod
    def _unique(
        values: List[str],
    ) -> List[str]:
        unique_values = []
        seen = set()

        for value in values:
            normalized_value = value.casefold()

            if normalized_value not in seen:
                seen.add(normalized_value)
                unique_values.append(value)

        return unique_values