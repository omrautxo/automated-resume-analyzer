import json
import random
from pathlib import Path
from typing import Dict, List


PROJECT_ROOT = Path(__file__).resolve().parents[1]

OUTPUT_FILE = (
    PROJECT_ROOT
    / "training"
    / "data"
    / "resume_annotations.json"
)

RANDOM_SEED = 42


CANDIDATES = [
    "Rahul Sharma",
    "Aarav Mehta",
    "Neha Kulkarni",
    "Riya Singh",
    "Kabir Joshi",
    "Ishita Rao",
    "Vikram Patil",
    "Sofia Martinez",
    "Arjun Nair",
    "Meera Iyer",
    "Dev Malhotra",
    "Ananya Deshmukh",
    "Rohan Verma",
    "Priya Nair",
    "Aditya Shah",
    "Sneha Kapoor",
    "Kunal Rao",
    "Pooja Menon",
    "Harsh Vardhan",
    "Nisha Patil",
]


UNIVERSITIES = [
    "Universal SkillTech University",
    "University of Mumbai",
    "University of Delhi",
    "Savitribai Phule Pune University",
    "Anna University",
    "Gujarat University",
    "Vellore Institute of Technology",
    "Banaras Hindu University",
    "Manipal University Jaipur",
    "NMIMS University",
    "Technical University of Madrid",
    "Cochin University of Science and Technology",
    "K. K. Wagh Institute of Engineering Education and Research",
    "Indian Institute of Technology Bombay",
    "National Institute of Technology Karnataka",
]


DEGREES = [
    "B.Tech in Artificial Intelligence and Machine Learning",
    "B.Tech in Computer Science",
    "B.E. in Computer Engineering",
    "B.Tech in Information Technology",
    "M.Sc. in Data Science",
    "B.Sc. in Statistics",
    "M.Sc. in Artificial Intelligence",
    "BCA",
    "MCA",
    "MBA",
    "Diploma in Computer Engineering",
    "B.Tech in Software Engineering",
    "B.Tech in Electronics and Communication Engineering",
]


COMPANIES = [
    "ABC Technologies",
    "CloudNova Technologies",
    "BrightStack Labs",
    "InsightWorks",
    "PixelCraft Studio",
    "LinguaAI",
    "Orbit Systems",
    "NetBridge Solutions",
    "Axis Consulting",
    "WebMosaic",
    "DataBridge Analytics",
    "FinEdge Solutions",
    "NovaTech Systems",
    "VisionAI Labs",
    "CodeSphere Technologies",
]


JOB_TITLES = [
    "Machine Learning Intern",
    "Machine Learning Engineer",
    "Data Analyst",
    "Data Analyst Intern",
    "Software Engineer",
    "Senior Software Engineer",
    "Frontend Developer",
    "Backend Developer",
    "Python Developer",
    "Project Coordinator",
    "DevOps Engineer",
    "Cloud Engineer",
    "NLP Intern",
    "AI Engineer",
    "Junior Developer",
]


TEMPLATES = [
    (
        "{candidate} completed {degree} from {university}.",
        [
            ("candidate", "CANDIDATE_NAME"),
            ("degree", "DEGREE"),
            ("university", "UNIVERSITY"),
        ],
    ),
    (
        "{candidate} is a {job_title} at {company}.",
        [
            ("candidate", "CANDIDATE_NAME"),
            ("job_title", "JOB_TITLE"),
            ("company", "COMPANY"),
        ],
    ),
    (
        "Name: {candidate}\nEducation: {degree}\nInstitution: "
        "{university}",
        [
            ("candidate", "CANDIDATE_NAME"),
            ("degree", "DEGREE"),
            ("university", "UNIVERSITY"),
        ],
    ),
    (
        "Professional Experience\n{job_title} - {company}",
        [
            ("job_title", "JOB_TITLE"),
            ("company", "COMPANY"),
        ],
    ),
    (
        "{candidate}\n{job_title} at {company}\nGraduate of "
        "{university}",
        [
            ("candidate", "CANDIDATE_NAME"),
            ("job_title", "JOB_TITLE"),
            ("company", "COMPANY"),
            ("university", "UNIVERSITY"),
        ],
    ),
    (
        "I am {candidate}, currently working as a {job_title} "
        "with {company}. I hold a {degree} from {university}.",
        [
            ("candidate", "CANDIDATE_NAME"),
            ("job_title", "JOB_TITLE"),
            ("company", "COMPANY"),
            ("degree", "DEGREE"),
            ("university", "UNIVERSITY"),
        ],
    ),
    (
        "EDUCATION\n{degree}\n{university}\n\nEXPERIENCE\n"
        "{job_title}\n{company}",
        [
            ("degree", "DEGREE"),
            ("university", "UNIVERSITY"),
            ("job_title", "JOB_TITLE"),
            ("company", "COMPANY"),
        ],
    ),
    (
        "Candidate {candidate} studied at {university} and later "
        "joined {company} as a {job_title}.",
        [
            ("candidate", "CANDIDATE_NAME"),
            ("university", "UNIVERSITY"),
            ("company", "COMPANY"),
            ("job_title", "JOB_TITLE"),
        ],
    ),
]


def locate_entity(
    text: str,
    value: str,
    label: str,
) -> Dict[str, object]:
    """
    Locate an entity value inside the generated text.
    """

    start = text.find(value)

    if start == -1:
        raise ValueError(
            f"Entity value '{value}' was not found in: {text}"
        )

    end = start + len(value)

    return {
        "start": start,
        "end": end,
        "label": label,
        "text": value,
    }


def create_example(
    template: str,
    entity_fields: List[tuple[str, str]],
    values: Dict[str, str],
) -> Dict[str, object]:
    """
    Render a template and calculate exact entity offsets.
    """

    text = template.format(**values)
    entities = []

    for field_name, label in entity_fields:
        entity_value = values[field_name]

        entities.append(
            locate_entity(
                text=text,
                value=entity_value,
                label=label,
            )
        )

    entities.sort(
        key=lambda entity: int(entity["start"])
    )

    return {
        "text": text,
        "entities": entities,
    }


def generate_training_examples(
    number_of_examples: int = 240,
) -> List[Dict[str, object]]:
    """
    Generate varied annotated resume sentences.
    """

    random.seed(RANDOM_SEED)

    examples = []
    seen_texts = set()

    attempts = 0
    maximum_attempts = number_of_examples * 20

    while (
        len(examples) < number_of_examples
        and attempts < maximum_attempts
    ):
        attempts += 1

        template, entity_fields = random.choice(
            TEMPLATES
        )

        values = {
            "candidate": random.choice(CANDIDATES),
            "university": random.choice(UNIVERSITIES),
            "degree": random.choice(DEGREES),
            "company": random.choice(COMPANIES),
            "job_title": random.choice(JOB_TITLES),
        }

        example = create_example(
            template=template,
            entity_fields=entity_fields,
            values=values,
        )

        if example["text"] in seen_texts:
            continue

        seen_texts.add(example["text"])
        examples.append(example)

    if len(examples) < number_of_examples:
        raise RuntimeError(
            "Unable to generate enough unique examples."
        )

    random.shuffle(examples)

    return examples


def main() -> None:
    """
    Generate and save custom resume NER annotations.
    """

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    examples = generate_training_examples(
        number_of_examples=240
    )

    payload = {
        "dataset_name": "Synthetic Resume NER Dataset",
        "version": "1.0",
        "labels": [
            "CANDIDATE_NAME",
            "UNIVERSITY",
            "DEGREE",
            "COMPANY",
            "JOB_TITLE",
        ],
        "example_count": len(examples),
        "examples": examples,
    }

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8",
    ) as output_file:
        json.dump(
            payload,
            output_file,
            indent=4,
            ensure_ascii=False,
        )

    print(
        f"Created {len(examples)} annotated examples."
    )

    print(
        f"Training data saved to: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()