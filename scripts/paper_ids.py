"""Identifier syntax shared by local conversion and network retrieval."""

import re

# 新格式：2306.12345 / 2306.12345v2；旧格式（2007年前）：hep-th/9901001、math.GT/0309136
ARXIV_ID_RE = re.compile(
    r"^(arxiv:)?(\d{4}\.\d{4,5}(?:v\d+)?|[a-z-]+(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?)$",
    re.IGNORECASE,
)
