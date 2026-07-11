import json
import random
from pathlib import Path
from typing import Dict, List, Tuple

import spacy
from spacy.language import Language
from spacy.scorer import Scorer
from spacy.training import Example
from spacy.util import minibatch


PROJECT_ROOT = Path(__file__).resolve().parents[1]

TRAINING_DATA_FILE = (
    PROJECT_ROOT
    / "training"
    / "data"
    / "resume_annotations.json"
)

OUTPUT_DIRECTORY = (
    PROJECT_ROOT
    / "training"
    / "output"
    / "resume_ner_model"
)

METRICS_FILE = (
    PROJECT_ROOT
    / "training"
    / "output"
    / "training_metrics.json"
)

BASE_MODEL = "en_core_web_sm"

RANDOM_SEED = 42
TRAINING_EPOCHS = 30
DROPOUT_RATE = 0.25
VALIDATION_RATIO = 0.20


def load_annotation_data() -> List[Dict[str, object]]:
    """
    Load annotated resume examples.
    """

    if not TRAINING_DATA_FILE.exists():
        raise FileNotFoundError(
            "Training data was not found. Run:\n"
            "python training/create_training_data.py"
        )

    with TRAINING_DATA_FILE.open(
        "r",
        encoding="utf-8",
    ) as input_file:
        payload = json.load(input_file)

    examples = payload.get("examples", [])

    if not examples:
        raise ValueError(
            "No training examples were found."
        )

    return examples


def convert_annotations(
    raw_examples: List[Dict[str, object]],
) -> List[Tuple[str, Dict[str, object]]]:
    """
    Convert JSON annotations into spaCy's training format.
    """

    converted_examples = []

    for raw_example in raw_examples:
        text = str(raw_example["text"])
        entities = []

        for entity in raw_example["entities"]:
            entities.append(
                (
                    int(entity["start"]),
                    int(entity["end"]),
                    str(entity["label"]),
                )
            )

        converted_examples.append(
            (
                text,
                {
                    "entities": entities,
                },
            )
        )

    return converted_examples


def create_spacy_examples(
    nlp: Language,
    annotations: List[Tuple[str, Dict[str, object]]],
) -> List[Example]:
    """
    Create validated spaCy Example objects.
    """

    examples = []

    for text, annotation in annotations:
        document = nlp.make_doc(text)

        example = Example.from_dict(
            document,
            annotation,
        )

        examples.append(example)

    return examples


def evaluate_model(
    nlp: Language,
    annotations: List[Tuple[str, Dict[str, object]]],
) -> Dict[str, object]:
    """
    Evaluate the NER model against validation annotations.
    """

    evaluation_examples = []

    for text, annotation in annotations:
        predicted_document = nlp(text)

        reference_document = nlp.make_doc(text)

        reference_example = Example.from_dict(
            reference_document,
            annotation,
        )

        evaluation_example = Example(
            predicted_document,
            reference_example.reference,
        )

        evaluation_examples.append(
            evaluation_example
        )

    scorer = Scorer()

    scores = scorer.score(
        evaluation_examples
    )

    return {
        "precision": float(
            scores.get("ents_p", 0.0)
        ),
        "recall": float(
            scores.get("ents_r", 0.0)
        ),
        "f1": float(
            scores.get("ents_f", 0.0)
        ),
        "per_type": scores.get(
            "ents_per_type",
            {},
        ),
    }


def split_dataset(
    annotations: List[Tuple[str, Dict[str, object]]],
) -> Tuple[
    List[Tuple[str, Dict[str, object]]],
    List[Tuple[str, Dict[str, object]]],
]:
    """
    Split examples into training and validation sets.
    """

    random.seed(RANDOM_SEED)

    shuffled_annotations = annotations.copy()

    random.shuffle(
        shuffled_annotations
    )

    validation_size = max(
        1,
        int(
            len(shuffled_annotations)
            * VALIDATION_RATIO
        ),
    )

    validation_data = shuffled_annotations[
        :validation_size
    ]

    training_data = shuffled_annotations[
        validation_size:
    ]

    return training_data, validation_data


def load_base_model() -> Language:
    """
    Load the pretrained English pipeline.
    """

    try:
        return spacy.load(
            BASE_MODEL
        )

    except OSError as error:
        raise RuntimeError(
            "The spaCy English model is missing. Run:\n"
            "python -m spacy download en_core_web_sm"
        ) from error


def save_metrics(
    history: List[Dict[str, object]],
    best_metrics: Dict[str, object],
) -> None:
    """
    Save training and validation metrics.
    """

    METRICS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    payload = {
        "base_model": BASE_MODEL,
        "epochs": TRAINING_EPOCHS,
        "dropout": DROPOUT_RATE,
        "best_validation_metrics": best_metrics,
        "history": history,
    }

    with METRICS_FILE.open(
        "w",
        encoding="utf-8",
    ) as metrics_file:
        json.dump(
            payload,
            metrics_file,
            indent=4,
            ensure_ascii=False,
        )


def main() -> None:
    """
    Fine-tune spaCy NER using resume-specific entities.
    """

    raw_examples = load_annotation_data()

    annotations = convert_annotations(
        raw_examples
    )

    training_data, validation_data = split_dataset(
        annotations
    )

    nlp = load_base_model()

    ner = nlp.get_pipe("ner")

    custom_labels = {
        entity_label
        for _, annotation in annotations
        for _, _, entity_label in annotation[
            "entities"
        ]
    }

    for label in sorted(custom_labels):
        ner.add_label(label)

    trainable_pipe_names = [
        "ner",
    ]

    other_pipe_names = [
        pipe_name
        for pipe_name in nlp.pipe_names
        if pipe_name not in trainable_pipe_names
    ]

    print(
        f"Training examples: {len(training_data)}"
    )

    print(
        f"Validation examples: {len(validation_data)}"
    )

    print(
        "Custom labels: "
        + ", ".join(sorted(custom_labels))
    )

    history = []
    best_f1 = -1.0
    best_metrics: Dict[str, object] = {}

    random.seed(RANDOM_SEED)

    with nlp.disable_pipes(
        *other_pipe_names
    ):
        training_examples = create_spacy_examples(
            nlp,
            training_data,
        )

        optimizer = nlp.resume_training()

        for epoch in range(
            1,
            TRAINING_EPOCHS + 1,
        ):
            random.shuffle(
                training_examples
            )

            losses = {}

            batches = minibatch(
                training_examples,
                size=8,
            )

            for batch in batches:
                nlp.update(
                    batch,
                    drop=DROPOUT_RATE,
                    losses=losses,
                    sgd=optimizer,
                )

            metrics = evaluate_model(
                nlp=nlp,
                annotations=validation_data,
            )

            epoch_result = {
                "epoch": epoch,
                "ner_loss": float(
                    losses.get("ner", 0.0)
                ),
                "precision": metrics["precision"],
                "recall": metrics["recall"],
                "f1": metrics["f1"],
            }

            history.append(
                epoch_result
            )

            print(
                f"Epoch {epoch:02d}/{TRAINING_EPOCHS} | "
                f"Loss: {epoch_result['ner_loss']:.4f} | "
                f"Precision: {metrics['precision']:.4f} | "
                f"Recall: {metrics['recall']:.4f} | "
                f"F1: {metrics['f1']:.4f}"
            )

            if metrics["f1"] > best_f1:
                best_f1 = metrics["f1"]
                best_metrics = metrics

                OUTPUT_DIRECTORY.parent.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                nlp.to_disk(
                    OUTPUT_DIRECTORY
                )

                print(
                    "Saved new best model to: "
                    f"{OUTPUT_DIRECTORY}"
                )

    save_metrics(
        history=history,
        best_metrics=best_metrics,
    )

    print("\nTraining completed.")

    print(
        f"Best validation F1: {best_f1:.4f}"
    )

    print(
        f"Model saved to: {OUTPUT_DIRECTORY}"
    )

    print(
        f"Metrics saved to: {METRICS_FILE}"
    )


if __name__ == "__main__":
    main()