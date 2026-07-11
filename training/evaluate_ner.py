import json
from pathlib import Path
from typing import Dict, List, Tuple

import spacy
from spacy.scorer import Scorer
from spacy.training import Example


PROJECT_ROOT = Path(__file__).resolve().parents[1]

MODEL_DIRECTORY = (
    PROJECT_ROOT
    / "training"
    / "output"
    / "resume_ner_model"
)

ANNOTATION_FILE = (
    PROJECT_ROOT
    / "training"
    / "data"
    / "resume_annotations.json"
)

TEST_RATIO = 0.20


def load_annotations() -> List[
    Tuple[str, Dict[str, object]]
]:
    """
    Load the final portion of the dataset for evaluation.
    """

    with ANNOTATION_FILE.open(
        "r",
        encoding="utf-8",
    ) as input_file:
        payload = json.load(input_file)

    examples = payload["examples"]

    test_size = max(
        1,
        int(len(examples) * TEST_RATIO),
    )

    selected_examples = examples[
        -test_size:
    ]

    converted = []

    for example in selected_examples:
        entities = [
            (
                int(entity["start"]),
                int(entity["end"]),
                str(entity["label"]),
            )
            for entity in example["entities"]
        ]

        converted.append(
            (
                str(example["text"]),
                {
                    "entities": entities,
                },
            )
        )

    return converted


def evaluate() -> Dict[str, object]:
    """
    Evaluate the saved custom NER model.
    """

    if not MODEL_DIRECTORY.exists():
        raise FileNotFoundError(
            "Custom model was not found. Run:\n"
            "python training/train_ner.py"
        )

    nlp = spacy.load(
        MODEL_DIRECTORY
    )

    annotations = load_annotations()

    evaluation_examples = []

    for text, annotation in annotations:
        prediction = nlp(text)

        reference_document = nlp.make_doc(text)

        reference_example = Example.from_dict(
            reference_document,
            annotation,
        )

        evaluation_examples.append(
            Example(
                prediction,
                reference_example.reference,
            )
        )

    scorer = Scorer()

    scores = scorer.score(
        evaluation_examples
    )

    return {
        "precision": scores.get(
            "ents_p",
            0.0,
        ),
        "recall": scores.get(
            "ents_r",
            0.0,
        ),
        "f1": scores.get(
            "ents_f",
            0.0,
        ),
        "per_type": scores.get(
            "ents_per_type",
            {},
        ),
    }


def main() -> None:
    """
    Run evaluation and display the results.
    """

    results = evaluate()

    print("\nCUSTOM RESUME NER EVALUATION")
    print("=" * 60)

    print(
        f"Precision: {results['precision']:.4f}"
    )

    print(
        f"Recall:    {results['recall']:.4f}"
    )

    print(
        f"F1 Score:  {results['f1']:.4f}"
    )

    print("\nPER-ENTITY RESULTS")
    print("=" * 60)

    for label, metrics in results[
        "per_type"
    ].items():
        print(f"\n{label}")

        print(
            f"  Precision: "
            f"{metrics.get('p', 0.0):.4f}"
        )

        print(
            f"  Recall:    "
            f"{metrics.get('r', 0.0):.4f}"
        )

        print(
            f"  F1 Score:  "
            f"{metrics.get('f', 0.0):.4f}"
        )


if __name__ == "__main__":
    main()