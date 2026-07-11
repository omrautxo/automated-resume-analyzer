import re
from collections import Counter
from typing import Dict, List, Set

from resume_analyzer.skill_extractor import SkillExtractor


class JobMatcher:
    """
    Compare a parsed resume against a job description.
    """

    STOP_WORDS = {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "has",
        "have",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "our",
        "that",
        "the",
        "their",
        "this",
        "to",
        "we",
        "will",
        "with",
        "you",
        "your",
        "candidate",
        "job",
        "role",
        "work",
        "working",
        "experience",
        "required",
        "preferred",
        "responsibilities",
        "responsibility",
        "requirements",
        "skills",
        "ability",
        "knowledge",
        "strong",
        "good",
        "excellent",
        "years",
        "year",
    }

    def __init__(
        self,
        skill_extractor: SkillExtractor,
    ):
        self.skill_extractor = skill_extractor

    def match(
        self,
        resume_text: str,
        job_description: str,
        structured_data: Dict[str, object] | None = None,
    ) -> Dict[str, object]:
        """
        Compare resume content with a job description.
        """

        if not job_description or not job_description.strip():
            raise ValueError(
                "Job description cannot be empty."
            )

        if not resume_text or not resume_text.strip():
            raise ValueError(
                "Resume text cannot be empty."
            )

        resume_skills_result = (
            self.skill_extractor.extract_skills(
                resume_text
            )
        )

        job_skills_result = (
            self.skill_extractor.extract_skills(
                job_description
            )
        )

        resume_skills = set(
            resume_skills_result["all_skills"]
        )

        required_skills = set(
            job_skills_result["all_skills"]
        )

        matched_skills = sorted(
            resume_skills.intersection(
                required_skills
            ),
            key=str.casefold,
        )

        missing_skills = sorted(
            required_skills.difference(
                resume_skills
            ),
            key=str.casefold,
        )

        additional_resume_skills = sorted(
            resume_skills.difference(
                required_skills
            ),
            key=str.casefold,
        )

        skill_match_percentage = (
            self._calculate_skill_match(
                matched_skills=matched_skills,
                required_skills=required_skills,
            )
        )

        keyword_result = self._calculate_keyword_match(
            resume_text=resume_text,
            job_description=job_description,
        )

        profile_completeness = (
            self._calculate_profile_completeness(
                structured_data or {}
            )
        )

        ats_score = self._calculate_ats_score(
            skill_match_percentage=skill_match_percentage,
            keyword_match_percentage=keyword_result[
                "keyword_match_percentage"
            ],
            profile_completeness=profile_completeness,
        )

        return {
            "ats_score": ats_score,
            "recommendation": self._get_recommendation(
                ats_score
            ),
            "skill_match_percentage": (
                skill_match_percentage
            ),
            "keyword_match_percentage": (
                keyword_result[
                    "keyword_match_percentage"
                ]
            ),
            "profile_completeness_percentage": (
                profile_completeness
            ),
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "additional_resume_skills": (
                additional_resume_skills
            ),
            "required_job_skills": sorted(
                required_skills,
                key=str.casefold,
            ),
            "matched_keywords": keyword_result[
                "matched_keywords"
            ],
            "missing_keywords": keyword_result[
                "missing_keywords"
            ],
            "scoring_breakdown": {
                "skill_match_weight": 60,
                "keyword_match_weight": 30,
                "profile_completeness_weight": 10,
            },
        }

    @staticmethod
    def _calculate_skill_match(
        matched_skills: List[str],
        required_skills: Set[str],
    ) -> float:
        """
        Calculate the percentage of job skills found in the resume.
        """

        if not required_skills:
            return 100.0

        score = (
            len(matched_skills)
            / len(required_skills)
        ) * 100

        return round(
            score,
            2,
        )

    def _calculate_keyword_match(
        self,
        resume_text: str,
        job_description: str,
    ) -> Dict[str, object]:
        """
        Compare important job-description keywords with resume text.
        """

        resume_keywords = set(
            self._extract_keywords(
                resume_text
            )
        )

        job_keyword_counts = Counter(
            self._extract_keywords(
                job_description
            )
        )

        important_job_keywords = {
            keyword
            for keyword, frequency
            in job_keyword_counts.items()
            if frequency >= 1
        }

        matched_keywords = sorted(
            important_job_keywords.intersection(
                resume_keywords
            )
        )

        missing_keywords = sorted(
            important_job_keywords.difference(
                resume_keywords
            )
        )

        if not important_job_keywords:
            percentage = 100.0
        else:
            percentage = (
                len(matched_keywords)
                / len(important_job_keywords)
            ) * 100

        return {
            "keyword_match_percentage": round(
                percentage,
                2,
            ),
            "matched_keywords": matched_keywords[
                :30
            ],
            "missing_keywords": missing_keywords[
                :30
            ],
        }

    def _extract_keywords(
        self,
        text: str,
    ) -> List[str]:
        """
        Extract meaningful normalized words.
        """

        words = re.findall(
            r"\b[A-Za-z][A-Za-z0-9+#.-]{2,}\b",
            text.casefold(),
        )

        keywords = []

        for word in words:
            cleaned_word = word.strip(
                ".,;:()[]{}"
            )

            if not cleaned_word:
                continue

            if cleaned_word in self.STOP_WORDS:
                continue

            if cleaned_word.isdigit():
                continue

            keywords.append(
                cleaned_word
            )

        return keywords

    @staticmethod
    def _calculate_profile_completeness(
        structured_data: Dict[str, object],
    ) -> float:
        """
        Score whether important resume sections contain data.
        """

        checks = [
            bool(
                structured_data.get(
                    "summary"
                )
            ),
            bool(
                structured_data.get(
                    "education"
                )
            ),
            bool(
                structured_data.get(
                    "experience"
                )
            ),
            bool(
                structured_data.get(
                    "projects"
                )
            ),
            bool(
                structured_data.get(
                    "certifications"
                )
            ),
        ]

        completed = sum(
            checks
        )

        score = (
            completed
            / len(checks)
        ) * 100

        return round(
            score,
            2,
        )

    @staticmethod
    def _calculate_ats_score(
        skill_match_percentage: float,
        keyword_match_percentage: float,
        profile_completeness: float,
    ) -> float:
        """
        Calculate a weighted ATS compatibility score.
        """

        score = (
            skill_match_percentage * 0.60
            + keyword_match_percentage * 0.30
            + profile_completeness * 0.10
        )

        return round(
            min(score, 100.0),
            2,
        )

    @staticmethod
    def _get_recommendation(
        ats_score: float,
    ) -> str:
        """
        Convert the numeric score into a readable result.
        """

        if ats_score >= 85:
            return "Excellent match"

        if ats_score >= 70:
            return "Good match"

        if ats_score >= 55:
            return "Moderate match"

        if ats_score >= 40:
            return "Weak match"

        return "Low match"