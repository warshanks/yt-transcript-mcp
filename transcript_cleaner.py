import re

def clean_vtt(content: str) -> str:
    """
    Parses a VTT string, removes tags, dedupes lines, and returns plain text.
    """
    lines = content.splitlines()
    cleaned_lines = []

    # Regex to match partial timestamp lines like "00:00:00.160 --> 00:00:02.629"
    # and simple timestamps "<00:00:00.480>"
    timestamp_pattern = re.compile(r'(\d{2}:\d{2}:\d{2}\.\d{3})')
    # Regex for tags like <c>, <00:00:01.040>, </c>
    tag_pattern = re.compile(r'<[^>]+>')

    seen_lines = []

    for line in lines:
        line = line.strip()

        # Skip empty lines
        if not line:
            continue

        # Skip Header lines
        if line == "WEBVTT" or line.startswith("Kind:") or line.startswith("Language:"):
            continue

        # Check if it's a timestamp line (arrow format)
        if "-->" in line:
            continue

        # Strip all XML/HTML-like tags
        # Note: We do this before checking if it's empty again, because a line might be just tags
        text_only = tag_pattern.sub('', line)
        text_only = text_only.strip()

        # Replace specific censorship pattern
        text_only = text_only.replace('[&nbsp;__&nbsp;]', '[Censored]')

        if not text_only:
            continue

        # Deduplication strategy:
        # If this line is exactly the same as the last added line, skip it.
        if seen_lines and text_only == seen_lines[-1]:
            continue

        seen_lines.append(text_only)

    return " ".join(seen_lines)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            print(clean_vtt(f.read()))
