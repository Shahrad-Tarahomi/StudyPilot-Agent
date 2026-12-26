TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_documents",
            "description": (
                "List all available educational documents. "
                "Use this tool to find exact filenames."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_powerpoint",
            "description": (
                "Read the text content of a specific slide "
                "from a PowerPoint presentation. "
                "Use the exact filename in the catalog."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Exact PowerPoint filename including .pptx"
                    },
                    "slide_number": {
                        "type": "integer",
                        "description": "Slide number starting from 1",
                        "minimum": 1
                    }
                },
                "required": ["filename", "slide_number"],
                "additionalProperties": False
            }
        }
    }
]
TOOLS.append(
    {
        "type": "function",
        "function": {
            "name": "read_pdf",
            "description": (
                "Read the text of a specific PDF page. "
                "Use the exact filename returned by "
                "list_documents."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Exact PDF filename"
                    },
                    "page_number": {
                        "type": "integer",
                        "description": "Page number starting from 1",
                        "minimum": 1
                    }
                },
                "required": [
                    "filename",
                    "page_number"
                ],
                "additionalProperties": False
            }
        }
    }
)
TOOLS.append(
    {
        "type": "function",

        "function": {

            "name": "search_documents",

            "description": (
                "Search university lecture materials "
                "using multilingual semantic retrieval. "
                "Generate a focused search query and "
                "its English academic equivalent."
            ),

            "parameters": {

                "type": "object",

                "properties": {

                    "query": {

                        "type": "string",

                        "description": (
                            "A focused search query in "
                            "the student's original language."
                        )
                    },

                    "english_query": {

                        "type": "string",

                        "description": (
                            "An accurate English academic "
                            "search query using standard "
                            "technical terminology."
                        )
                    }
                },

                "required": [
                    "query",
                    "english_query"
                ],

                "additionalProperties": False
            }
        }
    }
)

TOOLS.append({
    "type": "function",
    "function": {
        "name": "read_full_document",
        "description": "Summarize, quiz, briefly review or compare a file. For full teaching use teach_lecture. Resolve follow-ups from history. Use the exact catalog filename.",
        "parameters": {
            "type": "object",
            "properties": {"filename": {"type": "string"}},
            "required": ["filename"],
            "additionalProperties": False
        }
    }
})

TOOLS.append({
    "type": "function",
    "function": {
        "name": "teach_lecture",
        "description": "Teach one entire lecture or explain a named lecture in Persian, slide by slide, optionally only a slide range. Use this alone.",
        "parameters": {
            "type": "object",
            "properties": {"filename": {"type":"string"},
                "start_slide": {"type":"integer", "description": "First slide, 1 if not specified"},
                "end_slide": {"type":"integer", "description": "Last slide, 9999 if not specified"}},
            "required": ["filename", "start_slide", "end_slide"],
            "additionalProperties": False
        }
    }
})
