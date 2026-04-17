from __future__ import annotations


TAXONOMY = {
    "missing-hsts": [{"framework": "OWASP Top 10", "id": "A05:2021"}, {"framework": "CWE", "id": "CWE-319"}],
    "weak-csp": [{"framework": "OWASP Top 10", "id": "A05:2021"}, {"framework": "CWE", "id": "CWE-693"}],
    "directory-listing": [{"framework": "OWASP Top 10", "id": "A01:2021"}, {"framework": "CWE", "id": "CWE-548"}],
    "insecure-cookie": [{"framework": "OWASP Top 10", "id": "A07:2021"}, {"framework": "CWE", "id": "CWE-614"}],
    "cors-wildcard": [{"framework": "OWASP Top 10", "id": "A05:2021"}, {"framework": "CWE", "id": "CWE-942"}],
    "reflected-input": [{"framework": "OWASP Top 10", "id": "A03:2021"}, {"framework": "CWE", "id": "CWE-79"}],
    "frontend-secrets": [{"framework": "OWASP Top 10", "id": "A02:2021"}, {"framework": "CWE", "id": "CWE-798"}],
    "session-persistence": [{"framework": "OWASP Top 10", "id": "A07:2021"}, {"framework": "CWE", "id": "CWE-384"}],
}


def taxonomy_for(code: str) -> list[dict]:
    return TAXONOMY.get(code, [{"framework": "OWASP Top 10", "id": "A05:2021"}])
