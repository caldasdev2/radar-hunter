# Contributing / Como contribuir

1. Open an issue describing the reproducible bug or feature proposal.
2. Fork the public repository when available; create a focused branch.
3. Install backend dependencies in an isolated virtual environment.
4. Run the tests from backend: python -m unittest discover -s tests -v.
5. Submit a pull request with a description, tests and limitations.

Use synthetic fixtures for tests. Do not commit feed URLs containing personal identifiers, API keys, customer data, or live databases. No scraping that bypasses access controls or provider terms. New connectors must document their source, allowed use, rate limits and licensing. Clearly distinguish feed observations from verified store prices.

Contribuições em português e inglês são bem-vindas. Preserve a origem dos dados e não apresente exemplos fictícios como ofertas reais.
