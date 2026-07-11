import argparse
import json
from pathlib import Path

from resume_analyzer import ResumeParser


def display_list(
    values: list,
) -> str:
    if not values:
        return "Not detected"

    return ", ".join(
        str(value)
        for value in values
    )


def load_job_description(
    job_description_path: str | None,
) -> str | None:
    """
    Load a job description from a text file.
    """

    if not job_description_path:
        return None

    path = Path(
        job_description_path
    )

    if not path.exists():
        raise FileNotFoundError(
            "Job description file not found: "
            f"{path}"
        )

    description = path.read_text(
        encoding="utf-8"
    ).strip()

    if not description:
        raise ValueError(
            "Job description file is empty."
        )

    return description


def main():
    argument_parser = argparse.ArgumentParser(
        description=(
            "Parse a PDF or DOCX resume "
            "and optionally calculate an ATS score."
        )
    )

    argument_parser.add_argument(
        "file_path",
        help="Path to the resume file",
    )

    argument_parser.add_argument(
        "--output",
        default="output/parsed_resume.json",
        help=(
            "Path where the JSON "
            "output will be saved"
        ),
    )

    argument_parser.add_argument(
        "--job-description",
        help=(
            "Optional path to a TXT file "
            "containing the job description"
        ),
    )

    args = argument_parser.parse_args()

    try:
        parser = ResumeParser()

        job_description = load_job_description(
            args.job_description
        )

        result = parser.parse_file(
            file_path=args.file_path,
            job_description=job_description,
        )

        output_path = Path(
            args.output
        )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with output_path.open(
            "w",
            encoding="utf-8",
        ) as output_file:
            json.dump(
                result,
                output_file,
                indent=4,
                ensure_ascii=False,
            )

        print(
            "\nResume processed successfully.\n"
        )

        print(
            "CANDIDATE CONTACT INFORMATION"
        )
        print("=" * 60)

        for field_name, field_value in result[
            "candidate"
        ].items():
            label = field_name.replace(
                "_",
                " ",
            ).title()

            print(
                f"{label}: "
                f"{field_value or 'Not detected'}"
            )

        print("\nEXTRACTED SKILLS")
        print("=" * 60)

        print(
            display_list(
                result[
                    "skills"
                ]["all_skills"]
            )
        )

        print("\nEXTRACTED ENTITIES")
        print("=" * 60)

        entities = result[
            "entities"
        ]

        for field_name in [
            "organizations",
            "companies",
            "universities",
            "degrees",
            "job_titles",
            "locations",
        ]:
            label = field_name.replace(
                "_",
                " ",
            ).title()

            print(
                f"{label}: "
                f"{display_list(entities.get(field_name, []))}"
            )

        job_match = result.get(
            "job_match"
        )

        if job_match:
            print("\nATS JOB MATCH")
            print("=" * 60)

            print(
                f"ATS Score: "
                f"{job_match['ats_score']}%"
            )

            print(
                f"Recommendation: "
                f"{job_match['recommendation']}"
            )

            print(
                "Skill Match: "
                f"{job_match['skill_match_percentage']}%"
            )

            print(
                "Keyword Match: "
                f"{job_match['keyword_match_percentage']}%"
            )

            print(
                "Profile Completeness: "
                f"{job_match['profile_completeness_percentage']}%"
            )

            print(
                "Matched Skills: "
                f"{display_list(job_match['matched_skills'])}"
            )

            print(
                "Missing Skills: "
                f"{display_list(job_match['missing_skills'])}"
            )

            print(
                "Missing Keywords: "
                f"{display_list(job_match['missing_keywords'])}"
            )

        print(
            f"\nJSON output saved to: "
            f"{output_path}"
        )

    except FileNotFoundError as error:
        print(
            f"\nFile error: {error}"
        )

    except json.JSONDecodeError as error:
        print(
            "\nJSON configuration error: "
            f"{error}"
        )

    except RuntimeError as error:
        print(
            f"\nModel error: {error}"
        )

    except ValueError as error:
        print(
            f"\nResume parsing error: {error}"
        )

    except Exception as error:
        print(
            f"\nUnexpected error: {error}"
        )


if __name__ == "__main__":
    main()