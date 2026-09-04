# Security Policy

The RepoDoctor team takes the security of our project and its users seriously. We appreciate the efforts of security researchers and developers in responsibly discovering and disclosing potential security vulnerabilities.

---

## Supported Versions

Only the latest minor release receive active security updates.

| Version | Supported |
| :--- | :---: |
| 0.1.x | :white_check_mark: |
| < 0.1.0 | :x: |

---

## Reporting a Vulnerability

If you discover a potential security vulnerability in RepoDoctor, please report it privately:

**DO NOT create a public GitHub issue or pull request for security vulnerabilities.**

Instead, please send an encrypted or private email to:

📧 **`security@repodoctor.org`**

### What to Include in Your Report

To help us investigate and triage your report efficiently, please include:

1. **Description**: Clear description of the vulnerability and its potential security impact.
2. **Steps to Reproduce**: Minimal, reproducible steps or a proof-of-concept repository.
3. **Affected Environment**: Operating system, Python version, and RepoDoctor version.
4. **Suggested Mitigation**: Any potential patches or defensive recommendations (if known).

---

## Our Security Response Process

- **Acknowledgment**: We aim to acknowledge receipt of your report within 48 hours.
- **Assessment**: We will investigate and confirm the issue within 5 business days.
- **Fix & Advisory**: Once resolved, we will publish a patch release along with a security advisory acknowledging your contribution (unless you request anonymity).
- **Public Disclosure**: We coordinate public disclosure with you after a patched release is published.

---

## Scope & Threat Model

RepoDoctor is a static analysis tool designed to inspect local files. Because it scans untrusted repositories, our security design strictly enforces:
- **No code execution**: RepoDoctor never executes scripts, setup tools, or imports code from scanned repositories.
- **Path boundary containment**: Traversal strictly ignores symlinks pointing outside the target repository root.
- **Resource exhaustion limits**: Tree depth is capped at 8 levels, and file inspection size is limited to 200 KB per file.
