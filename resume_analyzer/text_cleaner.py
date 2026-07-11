import re
import unicodedata


class TextCleaner:
    BULLET_CHARACTERS = r"[•●▪◦■□◆◇►▸➤➢✓✔]"

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean extracted resume text while preserving section structure.
        """

        if not text:
            return ""

        # Normalize Unicode characters.
        text = unicodedata.normalize("NFKC", text)

        # Normalize newline formats.
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")
        text = text.replace("\u00a0", " ")

        # Convert common bullet symbols into hyphens.
        text = re.sub(
            TextCleaner.BULLET_CHARACTERS,
            "-",
            text,
        )

        # pdfminer may extract bullets as lowercase L.
        text = re.sub(
            r"(?m)^\s*l\s+",
            "- ",
            text,
        )

        # Remove invisible control characters.
        text = "".join(
            character
            for character in text
            if character in {"\n", "\t"}
            or unicodedata.category(character)[0] != "C"
        )

        cleaned_lines = []
        previous_line = ""

        for line in text.splitlines():
            # Normalize multiple spaces and tabs.
            line = re.sub(r"[ \t]+", " ", line).strip()

            # Remove standalone page numbers.
            if re.fullmatch(
                r"(page\s*)?\d+(\s*of\s*\d+)?",
                line,
                flags=re.IGNORECASE,
            ):
                continue

            # Remove long separator lines.
            line = re.sub(r"[-_=]{4,}", "", line).strip()

            # Preserve only one blank line.
            if not line:
                if cleaned_lines and cleaned_lines[-1] != "":
                    cleaned_lines.append("")
                continue

            # Remove immediately repeated lines.
            if line.lower() == previous_line.lower():
                continue

            cleaned_lines.append(line)
            previous_line = line

        cleaned_text = "\n".join(cleaned_lines)

        # Remove excessive blank lines.
        cleaned_text = re.sub(r"\n{3,}", "\n\n", cleaned_text)

        return cleaned_text.strip()