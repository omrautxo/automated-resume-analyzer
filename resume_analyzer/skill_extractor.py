import json
import re
from pathlib import Path
from typing import Dict, List


class SkillExtractor:
    def __init__(self, skills_file: str = "data/skills.json"):
        """
        Load the skill knowledge base from a JSON file.
        """

        self.skills_file = Path(skills_file)
        self.skill_ontology = self._load_skills()

    def _load_skills(self) -> Dict[str, Dict[str, List[str]]]:
        """
        Read and validate the skill ontology.
        """

        if not self.skills_file.exists():
            raise FileNotFoundError(
                f"Skill knowledge base not found: {self.skills_file}"
            )

        with open(
            self.skills_file,
            "r",
            encoding="utf-8",
        ) as skills_file:
            data = json.load(skills_file)

        if not isinstance(data, dict):
            raise ValueError(
                "The skill knowledge base must contain a JSON object."
            )

        return data

    def extract_skills(self, text: str) -> dict:
        """
        Extract skills from resume text using aliases.

        Returns both a flat skill list and skills grouped by category.
        """

        if not text:
            return {
                "all_skills": [],
                "skills_by_category": {},
            }

        normalized_text = self._normalize_text(text)

        all_skills = []
        skills_by_category = {}

        for category, skills in self.skill_ontology.items():
            category_matches = []

            for canonical_skill, aliases in skills.items():
                search_terms = [canonical_skill, *aliases]

                if self._contains_any_skill(
                    normalized_text,
                    search_terms,
                ):
                    category_matches.append(canonical_skill)

                    if canonical_skill not in all_skills:
                        all_skills.append(canonical_skill)

            if category_matches:
                skills_by_category[category] = sorted(
                    category_matches,
                    key=str.lower,
                )

        all_skills = sorted(
            all_skills,
            key=str.lower,
        )

        return {
            "all_skills": all_skills,
            "skills_by_category": skills_by_category,
        }

    def _contains_any_skill(
        self,
        normalized_text: str,
        search_terms: List[str],
    ) -> bool:
        """
        Check whether any alias exists as a complete term.
        """

        for term in search_terms:
            normalized_term = self._normalize_text(term)

            if not normalized_term:
                continue

            pattern = (
                r"(?<![A-Za-z0-9])"
                + re.escape(normalized_term)
                + r"(?![A-Za-z0-9])"
            )

            if re.search(
                pattern,
                normalized_text,
                flags=re.IGNORECASE,
            ):
                return True

        return False

    @staticmethod
    def _normalize_text(text: str) -> str:
        """
        Normalize text without removing meaningful skill symbols.
        """

        text = text.casefold()

        text = text.replace("–", "-")
        text = text.replace("—", "-")

        text = re.sub(
            r"\s+",
            " ",
            text,
        )

        return text.strip()