import re
from pathlib import Path
from typing import Dict, List, Optional

import spacy
from spacy.language import Language


class EntityExtractor:
    DEGREE_PATTERNS = [
        r"\bB\.?\s?Tech\b[^\n]*",
        r"\bBachelor(?:'s)? of Technology\b[^\n]*",
        r"\bB\.?\s?E\.?\b[^\n]*",
        r"\bBachelor(?:'s)? of Engineering\b[^\n]*",
        r"\bB\.?\s?Sc\.?\b[^\n]*",
        r"\bBachelor(?:'s)? of Science\b[^\n]*",
        r"\bM\.?\s?Tech\b[^\n]*",
        r"\bMaster(?:'s)? of Technology\b[^\n]*",
        r"\bM\.?\s?Sc\.?\b[^\n]*",
        r"\bMaster(?:'s)? of Science\b[^\n]*",
        r"\bMBA\b[^\n]*",
        r"\bBCA\b[^\n]*",
        r"\bMCA\b[^\n]*",
        r"\bDiploma\b[^\n]*",
        r"\bPh\.?\s?D\.?\b[^\n]*",
    ]

    UNIVERSITY_KEYWORDS = {
        "university",
        "college",
        "institute",
        "school",
        "academy",
        "polytechnic",
    }

    CUSTOM_ENTITY_LABELS = {
        "CANDIDATE_NAME",
        "UNIVERSITY",
        "DEGREE",
        "COMPANY",
        "JOB_TITLE",
    }

    def __init__(
        self,
        model_name: str = "en_core_web_sm",
        custom_model_path: Optional[
            str | Path
        ] = None,
    ):
        """
        Load the custom resume NER model when available.

        Otherwise, fall back to the standard spaCy English model.
        """

        self.base_model_name = model_name

        if custom_model_path is None:
            project_root = Path(
                __file__
            ).resolve().parents[1]

            custom_model_path = (
                project_root
                / "training"
                / "output"
                / "resume_ner_model"
            )

        self.custom_model_path = Path(
            custom_model_path
        )

        self.using_custom_model = False

        self.nlp = self._load_model()

    def _load_model(self) -> Language:
        """
        Load custom or fallback spaCy pipeline.
        """

        if self.custom_model_path.exists():
            try:
                model = spacy.load(
                    self.custom_model_path
                )

                self.using_custom_model = True

                print(
                    "Loaded custom resume NER model: "
                    f"{self.custom_model_path}"
                )

                return model

            except Exception as error:
                print(
                    "Custom NER model could not be loaded. "
                    f"Using fallback model. Reason: {error}"
                )

        try:
            model = spacy.load(
                self.base_model_name
            )

            print(
                "Loaded fallback spaCy model: "
                f"{self.base_model_name}"
            )

            return model

        except OSError as error:
            raise RuntimeError(
                "No usable spaCy model was found. Run:\n"
                "python -m spacy download en_core_web_sm"
            ) from error

    def extract_entities(
        self,
        full_text: str,
        sections: Dict[str, str],
        candidate_name: Optional[str] = None,
    ) -> Dict[str, object]:
        """
        Extract general and resume-specific named entities.
        """

        doc = self.nlp(
            full_text
        )

        organizations: List[str] = []
        companies: List[str] = []
        universities: List[str] = []
        degrees: List[str] = []
        job_titles: List[str] = []
        locations: List[str] = []
        people: List[str] = []
        custom_candidate_names: List[str] = []

        for entity in doc.ents:
            value = self._clean_entity(
                entity.text
            )

            if not value:
                continue

            label = entity.label_

            if label == "CANDIDATE_NAME":
                self._append_unique(
                    custom_candidate_names,
                    value,
                )

            elif label == "UNIVERSITY":
                self._append_unique(
                    universities,
                    value,
                )

            elif label == "DEGREE":
                self._append_unique(
                    degrees,
                    value,
                )

            elif label == "COMPANY":
                self._append_unique(
                    companies,
                    value,
                )

                self._append_unique(
                    organizations,
                    value,
                )

            elif label == "JOB_TITLE":
                self._append_unique(
                    job_titles,
                    value,
                )

            elif label == "ORG":
                self._append_unique(
                    organizations,
                    value,
                )

            elif label in {
                "GPE",
                "LOC",
            }:
                self._append_unique(
                    locations,
                    value,
                )

            elif label == "PERSON":
                self._append_unique(
                    people,
                    value,
                )

        education_text = sections.get(
            "education",
            "",
        )

        heuristic_universities = (
            self.extract_universities(
                education_text=education_text,
                organizations=organizations,
            )
        )

        for university in heuristic_universities:
            self._append_unique(
                universities,
                university,
            )

        heuristic_degrees = self.extract_degrees(
            education_text
        )

        for degree in heuristic_degrees:
            self._append_unique(
                degrees,
                degree,
            )

        resolved_candidate_name = candidate_name

        if (
            not resolved_candidate_name
            and custom_candidate_names
        ):
            resolved_candidate_name = (
                custom_candidate_names[0]
            )

        if resolved_candidate_name:
            people = [
                person
                for person in people
                if person.casefold()
                != resolved_candidate_name.casefold()
            ]

        return {
            "candidate_name": resolved_candidate_name,
            "custom_candidate_names": (
                custom_candidate_names
            ),
            "people": people,
            "organizations": organizations,
            "companies": companies,
            "universities": universities,
            "degrees": degrees,
            "job_titles": job_titles,
            "locations": locations,
            "ner_model": (
                "custom_resume_ner"
                if self.using_custom_model
                else self.base_model_name
            ),
            "custom_model_active": (
                self.using_custom_model
            ),
        }

    def extract_universities(
        self,
        education_text: str,
        organizations: List[str],
    ) -> List[str]:
        """
        Detect university names using heuristic rules.
        """

        universities = []

        for line in education_text.splitlines():
            cleaned_line = self._clean_entity(
                line
            )

            lower_line = cleaned_line.casefold()

            if any(
                keyword in lower_line
                for keyword in self.UNIVERSITY_KEYWORDS
            ):
                self._append_unique(
                    universities,
                    cleaned_line,
                )

        for organization in organizations:
            lower_organization = (
                organization.casefold()
            )

            if any(
                keyword in lower_organization
                for keyword in self.UNIVERSITY_KEYWORDS
            ):
                self._append_unique(
                    universities,
                    organization,
                )

        return universities

    def extract_degrees(
        self,
        education_text: str,
    ) -> List[str]:
        """
        Extract degree titles using regular expressions.
        """

        degrees = []

        for pattern in self.DEGREE_PATTERNS:
            matches = re.findall(
                pattern,
                education_text,
                flags=re.IGNORECASE,
            )

            for match in matches:
                cleaned_degree = self._clean_entity(
                    match
                )

                if cleaned_degree:
                    self._append_unique(
                        degrees,
                        cleaned_degree,
                    )

        return degrees

    @staticmethod
    def _clean_entity(
        value: str,
    ) -> str:
        value = re.sub(
            r"\s+",
            " ",
            value,
        )

        value = value.strip(
            " ,;|:-"
        )

        return value.strip()

    @staticmethod
    def _append_unique(
        values: List[str],
        new_value: str,
    ) -> None:
        if not new_value:
            return

        existing_values = {
            value.casefold()
            for value in values
        }

        if (
            new_value.casefold()
            not in existing_values
        ):
            values.append(
                new_value
            )