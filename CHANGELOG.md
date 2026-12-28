# Changelog

## 2.0.0 — Unreleased

- Select Groq or GapGPT through environment variables, with separate model and key settings.
- Teach an inclusive range of slides or pages. Use the web controls or ask in Persian, Finglish or English.
- Save completed lesson batches to SQLite and resume from a reopened web chat.
- Handle transient provider errors through one bounded retry policy.
- Test range selection, retry limits, provider isolation and interrupted lessons offline.

Upgrading from Groq-only installations keeps the existing Groq settings by default. Previous answers that were never saved cannot be restored by this upgrade.
