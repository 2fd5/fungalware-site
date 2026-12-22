"""Populate the static legal notice in the Pages export, never in the Git sources."""

import json
import os
from html import escape
from pathlib import Path

details = json.loads(os.environ["SITE_BUSINESS_DETAILS"])
notice = Path("_site/privacy/index.html")
html = notice.read_text(encoding="utf-8")
for field in ("LEGAL_NAME", "REGISTERED_ADDRESS", "NIP"):
    value = details[field].strip()
    token = "{{" + field + "}}"
    if not value or html.count(token) != 3:
        raise ValueError(f"Check the three language versions and the setting for {field}")
    html = html.replace(token, escape(value))
if "{{" in html:
    raise ValueError("Unresolved field in the privacy notice")
notice.write_text(html, encoding="utf-8")
