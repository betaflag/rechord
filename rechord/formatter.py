"""Tab formatting and validation utilities."""

import yaml


class TabFormatter:
    """Formatter for guitar tablature files."""

    def __init__(self):
        """Initialize the tab formatter."""
        self.required_metadata = ["title", "artist"]
        self.optional_metadata = [
            "album",
            "year",
            "tuning",
            "capo",
            "difficulty",
            "genre",
            "tempo",
            "time_signature",
            "key",
            "tags",
        ]

    def parse_tab(self, content: str) -> dict:
        """Parse a tab file into structured data.

        Args:
            content: Raw tab content

        Returns:
            Dictionary with metadata and body content
        """
        result = {"metadata": {}, "body": "", "raw_content": content}

        if content.startswith("---"):
            metadata, body = self._extract_front_matter(content)
            result["metadata"] = metadata
            result["body"] = body.strip()
        else:
            result["body"] = content.strip()

        return result

    def _extract_front_matter(self, content: str) -> tuple[dict, str]:
        """Extract YAML front matter from content.

        Args:
            content: Content with potential front matter

        Returns:
            Tuple of (metadata dict, remaining content)
        """
        lines = content.split("\n")

        if lines[0] != "---":
            return {}, content

        end_index = -1
        for i in range(1, len(lines)):
            if lines[i] == "---":
                end_index = i
                break

        if end_index == -1:
            return {}, content

        try:
            yaml_content = "\n".join(lines[1:end_index])
            metadata = yaml.safe_load(yaml_content) or {}
            remaining = "\n".join(lines[end_index + 1 :])
            return metadata, remaining
        except yaml.YAMLError:
            return {}, content

    def validate_format(self, content: str) -> bool:
        """Validate that content follows the expected format.

        Args:
            content: Tab content to validate

        Returns:
            True if valid, False otherwise
        """
        try:
            parsed = self.parse_tab(content)

            for field in self.required_metadata:
                if field not in parsed["metadata"]:
                    return False

            if not parsed["body"]:
                return False

            if content.count("---") >= 2:
                if not content.startswith("---"):
                    return False

            return True

        except Exception:
            return False

    def format_tab(self, parsed_data: dict) -> str:
        """Format parsed tab data into markdown.

        Args:
            parsed_data: Parsed tab dictionary

        Returns:
            Formatted markdown string
        """
        output = []

        if parsed_data.get("metadata"):
            output.append("---")
            output.append(
                yaml.dump(parsed_data["metadata"], default_flow_style=False).strip()
            )
            output.append("---")
            output.append("")

        if parsed_data.get("body"):
            output.append(parsed_data["body"])

        return "\n".join(output).strip()

    def extract_metadata(self, content: str) -> dict:
        """Extract just the metadata from content.

        Args:
            content: Tab content

        Returns:
            Metadata dictionary
        """
        parsed = self.parse_tab(content)
        return parsed.get("metadata", {})
