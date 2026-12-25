def route_question(text: str) -> tuple[bool, bool]:

    required = (
        "طبق جزوه",
        "طبق اسلاید",
        "بر اساس جزوه",
        "براساس جزوه",
        "از روی جزوه",
        "طبق فایل"
    )

    keywords = (
        "جزوه",
        "اسلاید",
        "پاورپوینت",
        "فایل",
        "استادم",
        "صفحه",
        "منابع درس",
        "پی دی اف",
        "pdf",
        "pptx",
        "lecture",
        "slides",
        "my notes", "slide", "my files", "list files", "my pdf", "page ",
        "documents"
    )

    text = text.casefold()

    needs_sources = any(p in text for p in required)

    use_docs = needs_sources or any(
        w in text for w in keywords
    )

    return needs_sources, use_docs
