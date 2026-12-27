# Security Policy

## Reporting a Vulnerability

Please do **not** open a public GitHub issue for security vulnerabilities.
Instead, use GitHub's **Private Vulnerability Reporting** feature on this repository or contact the maintainer directly.

Please include:
- A clear description of the issue and potential impact.
- Minimal reproduction steps or affected file paths.
- Any suggested mitigation (optional).

## Secret Handling

- Never commit `.env` files or API keys (`LLM_API_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY`, etc.).
- Use `.env.example` as a template for local development only.
