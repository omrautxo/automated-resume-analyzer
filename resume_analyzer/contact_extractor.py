import re
from typing import Optional

import phonenumbers


class ContactExtractor:
    EMAIL_PATTERN = re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    )

    LINKEDIN_PATTERN = re.compile(
        r"(?:https?://)?(?:www\.)?"
        r"linkedin\.com/in/[A-Za-z0-9_-]+/?",
        re.IGNORECASE,
    )

    GITHUB_PATTERN = re.compile(
        r"(?:https?://)?(?:www\.)?"
        r"github\.com/[A-Za-z0-9_-]+/?",
        re.IGNORECASE,
    )

    URL_PATTERN = re.compile(
        r"(?<!@)"
        r"(?:https?://)?(?:www\.)?"
        r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"
        r"(?:/[^\s|,]*)?",
        re.IGNORECASE,
    )

    @classmethod
    def extract_contact_info(
        cls,
        header_text: str,
        full_text: str,
    ) -> dict:
        """
        Extract candidate name, email, phone number and profile URLs.
        """

        search_text = header_text or full_text

        email = cls.extract_email(search_text)
        phone = cls.extract_phone(search_text)
        linkedin = cls.extract_linkedin(full_text)
        github = cls.extract_github(full_text)

        portfolio = cls.extract_portfolio(
            text=full_text,
            email=email,
        )

        name = cls.extract_name(header_text)

        return {
            "name": name,
            "email": email,
            "phone": phone,
            "linkedin": linkedin,
            "github": github,
            "portfolio": portfolio,
        }

    @classmethod
    def extract_email(cls, text: str) -> Optional[str]:
        """
        Extract the first valid email address.
        """

        if not text:
            return None

        match = cls.EMAIL_PATTERN.search(text)

        if match:
            return match.group(0).lower()

        return None

    @staticmethod
    def extract_phone(text: str) -> Optional[str]:
        """
        Extract and normalize the first valid phone number.

        The default region is India, so numbers such as
        9876543210 are converted to +919876543210.
        """

        if not text:
            return None

        for match in phonenumbers.PhoneNumberMatcher(text, "IN"):
            phone_number = match.number

            if phonenumbers.is_valid_number(phone_number):
                return phonenumbers.format_number(
                    phone_number,
                    phonenumbers.PhoneNumberFormat.E164,
                )

        return None

    @classmethod
    def extract_linkedin(cls, text: str) -> Optional[str]:
        """
        Extract a LinkedIn profile URL.
        """

        if not text:
            return None

        match = cls.LINKEDIN_PATTERN.search(text)

        if match:
            return cls.normalize_url(match.group(0))

        return None

    @classmethod
    def extract_github(cls, text: str) -> Optional[str]:
        """
        Extract a GitHub profile URL.
        """

        if not text:
            return None

        match = cls.GITHUB_PATTERN.search(text)

        if match:
            return cls.normalize_url(match.group(0))

        return None

    @classmethod
    def extract_portfolio(
        cls,
        text: str,
        email: Optional[str],
    ) -> Optional[str]:
        """
        Extract a portfolio or personal website URL.

        Email addresses, LinkedIn URLs, GitHub URLs,
        and the candidate's email domain are ignored.
        """

        if not text:
            return None

        # Remove email addresses first so parts such as
        # rahul.sharma@example.com are not detected as URLs.
        text_without_emails = cls.EMAIL_PATTERN.sub(" ", text)

        urls = cls.URL_PATTERN.findall(text_without_emails)

        email_domain = None

        if email and "@" in email:
            email_domain = email.split("@", 1)[1].lower()

        ignored_domains = {
            "linkedin.com",
            "github.com",
        }

        if email_domain:
            ignored_domains.add(email_domain)

        for url in urls:
            normalized_url = cls.normalize_url(url)
            domain = cls.extract_domain(normalized_url)

            if domain in ignored_domains:
                continue

            if domain.endswith(".linkedin.com"):
                continue

            if domain.endswith(".github.com"):
                continue

            return normalized_url

        return None

    @staticmethod
    def extract_name(header_text: str) -> Optional[str]:
        """
        Estimate the candidate name from the resume header.
        """

        if not header_text:
            return None

        ignored_values = {
            "resume",
            "curriculum vitae",
            "cv",
            "profile",
            "professional summary",
        }

        for line in header_text.splitlines():
            line = line.strip()

            if not line:
                continue

            lower_line = line.lower()

            if lower_line in ignored_values:
                continue

            if "@" in line:
                continue

            if "|" in line:
                continue

            if re.search(r"\d", line):
                continue

            if "linkedin.com" in lower_line:
                continue

            if "github.com" in lower_line:
                continue

            cleaned_name = re.sub(
                r"[^A-Za-zÀ-ÿ .'-]",
                "",
                line,
            ).strip()

            cleaned_name = re.sub(
                r"\s+",
                " ",
                cleaned_name,
            )

            word_count = len(cleaned_name.split())

            if 2 <= word_count <= 5:
                return cleaned_name.title()

        return None

    @staticmethod
    def normalize_url(url: str) -> str:
        """
        Add HTTPS to URLs that do not contain a protocol.
        """

        url = url.strip().rstrip(".,;|/)")

        if not url.lower().startswith(("http://", "https://")):
            url = f"https://{url}"

        return url

    @staticmethod
    def extract_domain(url: str) -> str:
        """
        Extract the domain from a URL.
        """

        domain = re.sub(
            r"^https?://",
            "",
            url,
            flags=re.IGNORECASE,
        )

        domain = domain.split("/", 1)[0].lower()

        if domain.startswith("www."):
            domain = domain[4:]

        return domain