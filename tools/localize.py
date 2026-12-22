#!/usr/bin/env python3
"""Render the localized pages from the English HTML for GitHub Pages."""

import csv
import re
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit


ROOT = Path(__file__).resolve().parents[1]
SITE = "https://fungalware.com"
PAGES = ("/", "/press/", "/press/moving-oasis/", "/press/under-the-cap/")
LANGUAGES = {
    "en": ("", "English", "Site language"),
    "zh-CN": ("/zh-cn", "简体中文", "网站语言"),
    "pl": ("/pl", "Polski", "Język strony"),
}
SHARED_TEXT = {"Fungalware", "FUNGALWARE", "hello@fungalware.com", "Steam", "X", "YouTube"}
TEXT_ATTRIBUTES = {"alt", "aria-label", "placeholder", "data-clip-labels"}


def page_links(page, lang):
    prefix = LANGUAGES[lang][0]
    tags = [f'<link rel="canonical" href="{SITE}{prefix}{page}">']
    for code, (path, _, _) in LANGUAGES.items():
        tags.append(f'<link rel="alternate" hreflang="{code}" href="{SITE}{path}{page}">')
    tags.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}{page}">')
    tags.append('<link rel="stylesheet" href="/i18n/language.css">')
    tags.append('<script src="/i18n/language.js" defer></script>')
    return "\n".join(tags)


def language_switcher(page, lang):
    links = []
    for code, (path, name, _) in LANGUAGES.items():
        current = ' aria-current="page"' if code == lang else ""
        override = "?lang=en" if code == "en" else ""
        links.append(f'<a href="{path}{page}{override}" hreflang="{code}" lang="{code}"{current}>{name}</a>')
    label = LANGUAGES[lang][2]
    return f'<div class="language-switcher" role="group" aria-label="{label}">{"".join(links)}</div>'


def translate_url(value, page, lang):
    prefix = LANGUAGES[lang][0]
    url = urlsplit(value)
    if url.netloc == "store.steampowered.com" and lang != "en":
        steam_language = {"zh-CN": "schinese", "pl": "polish"}[lang]
        return urlunsplit(url._replace(query=f"l={steam_language}"))
    if value == "https://youtu.be/tk9BPzuD2-Q" and lang == "zh-CN":
        return "https://www.bilibili.com/video/BV17WCHzEENP/"
    if not url.path or url.netloc or url.scheme:
        return value

    path = urlsplit(urljoin(page, value)).path
    if path in PAGES:
        path = prefix + path
    elif path == "/privacy/" and lang != "en":
        return f"/privacy/#{lang.lower()}"
    elif path.endswith("/factsheet.txt"):
        path = path.removesuffix(".txt") + f".{lang.lower()}.txt"
    elif lang == "zh-CN" and path in {
        "/press/under-the-cap/trailer.mp4", "/press/under-the-cap/under-the-cap-press-kit.zip",
    }:
        path = prefix + path
        return urlunsplit(url._replace(path=path, query=url.query if path.endswith(".zip") else ""))
    return urlunsplit(url._replace(path=path))


class LocalizedHTML(HTMLParser):
    def __init__(self, page, lang, messages):
        super().__init__(convert_charrefs=True)
        self.page = page
        self.lang = lang
        self.messages = messages
        self.output = []
        self.raw_text = False

    def translate(self, text):
        key = text.strip()
        if key in self.messages:
            return text.replace(key, self.messages[key], 1)
        if any(char.isalpha() for char in key) and key not in SHARED_TEXT:
            raise ValueError(f"{self.page} [{self.lang}]: missing translation for {key!r}")
        return text

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        result = []
        for key, value in attrs:
            if tag == "html" and key == "lang":
                value = self.lang
            elif key in TEXT_ATTRIBUTES or key == "content" and (
                values.get("name") == "description" or values.get("property") in {"og:title", "og:description"}
            ):
                value = self.translate(value)
            elif key == "poster" and self.lang == "zh-CN" and translate_url(
                values.get("src", ""), self.page, self.lang
            ) == "/zh-cn/press/under-the-cap/trailer.mp4":
                value = "/zh-cn/press/under-the-cap/trailer-poster.jpg"
            elif key in {"href", "src", "poster"}:
                value = translate_url(value, self.page, self.lang)
            result.append(f' {key}="{escape(value, quote=True)}"' if value is not None else f" {key}")
        self.output.append(f"<{tag}{''.join(result)}>")
        if tag in {"script", "style"}:
            self.raw_text = True

    def handle_endtag(self, tag):
        self.output.append(f"</{tag}>")
        if tag in {"script", "style"}:
            self.raw_text = False

    def handle_data(self, data):
        self.output.append(data if self.raw_text else escape(self.translate(data), quote=False))

    def handle_decl(self, decl):
        self.output.append(f"<!{decl}>")

    def handle_comment(self, data):
        self.output.append(f"<!--{data}-->")


def main():
    with (ROOT / "i18n/messages.tsv").open(encoding="utf-8", newline="") as catalog:
        entries = csv.DictReader(catalog, delimiter="\t", quoting=csv.QUOTE_NONE)
        messages = {lang: {} for lang in LANGUAGES if lang != "en"}
        for row in entries:
            for lang, words in messages.items():
                if not row[lang] or row["en"] in words:
                    raise ValueError(f"Empty or duplicate translation for {row['en']!r} in {lang}")
                words[row["en"]] = row[lang]

    for page in PAGES:
        source = ROOT / page.lstrip("/") / "index.html"
        html = source.read_text(encoding="utf-8")
        if html.count("<!-- language-head -->") != 1 or html.count("<!-- language-nav -->") != 1:
            raise ValueError(f"Missing language placeholders in {source}")

        for lang, (prefix, _, _) in LANGUAGES.items():
            if lang == "en":
                document = html
            else:
                document = re.sub(r"(<!-- language-(head|nav) -->).*?(?=<!-- /language-\2 -->)", r"\1", html, flags=re.S)
                renderer = LocalizedHTML(page, lang, messages[lang])
                renderer.feed(document)
                renderer.close()
                document = "".join(renderer.output)

            for block, content in (("head", page_links(page, lang)), ("nav", language_switcher(page, lang))):
                pattern = rf"<!-- language-{block} -->.*?<!-- /language-{block} -->"
                document = re.sub(pattern, lambda _: f"<!-- language-{block} -->{content}<!-- /language-{block} -->", document, count=1, flags=re.S)
            target = ROOT / (prefix + page).lstrip("/") / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(document, encoding="utf-8")


if __name__ == "__main__":
    main()
