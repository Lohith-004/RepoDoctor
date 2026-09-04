"""Open-source readiness rules: LICENSE, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, and CHANGELOG."""

from __future__ import annotations

from repodoctor.context import RepositoryContext
from repodoctor.models import Category, Severity
from repodoctor.rules.base import HealthRule, RuleEvaluation


LICENSE_CANDIDATES = [
    "LICENSE",
    "LICENSE.md",
    "LICENSE.txt",
    "COPYING",
    "COPYING.md",
]

CONTRIBUTING_CANDIDATES = [
    "CONTRIBUTING.md",
    "CONTRIBUTING.rst",
    "CONTRIBUTING",
    ".github/CONTRIBUTING.md",
    "docs/CONTRIBUTING.md",
]

CODE_OF_CONDUCT_CANDIDATES = [
    "CODE_OF_CONDUCT.md",
    "CODE_OF_CONDUCT.rst",
    ".github/CODE_OF_CONDUCT.md",
]

SECURITY_POLICY_CANDIDATES = [
    "SECURITY.md",
    "SECURITY.rst",
    ".github/SECURITY.md",
]

CHANGELOG_CANDIDATES = [
    "CHANGELOG.md",
    "CHANGES.md",
    "HISTORY.md",
    "RELEASES.md",
]


class LicenseExistsRule(HealthRule):
    """Checks whether an open-source license file is present."""

    rule_id = "OSS001"
    category = Category.OPEN_SOURCE
    severity = Severity.HIGH
    title = "License file exists"
    description = "Verifies that an open-source license file is present in the repository."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        license_path = ctx.find_first_matching(LICENSE_CANDIDATES)
        if license_path:
            return self.pass_result(f"License file detected ({license_path}).")

        return self.fail_result(
            message="No LICENSE file was found.",
            explanation="Without an explicit license, default copyright applies and others cannot legally use or contribute to your code.",
            recommendation="Add a standard open-source license (such as MIT, Apache 2.0, or BSD) in a LICENSE file.",
            file_path="LICENSE",
        )


class ContributingGuideRule(HealthRule):
    """Checks whether a contributing guide exists."""

    rule_id = "OSS002"
    category = Category.OPEN_SOURCE
    severity = Severity.LOW
    title = "Contribution guide exists"
    description = "Checks for CONTRIBUTING.md outlining development setup and PR guidelines."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        contrib_path = ctx.find_first_matching(CONTRIBUTING_CANDIDATES)
        if contrib_path:
            return self.pass_result(f"Contributing guide detected ({contrib_path}).")

        return self.fail_result(
            message="No CONTRIBUTING.md guide was found.",
            explanation="A contributing guide establishes development workflows, testing requirements, and PR expectations for collaborators.",
            recommendation="Create a CONTRIBUTING.md file explaining local setup, testing instructions, and PR guidelines.",
            file_path="CONTRIBUTING.md",
        )


class CodeOfConductRule(HealthRule):
    """Checks whether a Code of Conduct exists."""

    rule_id = "OSS003"
    category = Category.OPEN_SOURCE
    severity = Severity.LOW
    title = "Code of Conduct exists"
    description = "Checks for CODE_OF_CONDUCT.md setting community standards."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        coc_path = ctx.find_first_matching(CODE_OF_CONDUCT_CANDIDATES)
        if coc_path:
            return self.pass_result(f"Code of Conduct detected ({coc_path}).")

        return self.fail_result(
            message="No CODE_OF_CONDUCT.md was found.",
            explanation="A Code of Conduct outlines acceptable behavior and reporting procedures, fostering a safe and welcoming community.",
            recommendation="Adopt a recognized standard such as the Contributor Covenant in CODE_OF_CONDUCT.md.",
            file_path="CODE_OF_CONDUCT.md",
        )


class SecurityPolicyRule(HealthRule):
    """Checks whether a security policy (SECURITY.md) exists."""

    rule_id = "OSS004"
    category = Category.OPEN_SOURCE
    severity = Severity.MEDIUM
    title = "Security policy exists"
    description = "Checks for SECURITY.md outlining responsible disclosure instructions."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        sec_path = ctx.find_first_matching(SECURITY_POLICY_CANDIDATES)
        if sec_path:
            return self.pass_result(f"Security policy detected ({sec_path}).")

        return self.fail_result(
            message="No SECURITY.md policy was found.",
            explanation="A security policy provides researchers and users a confidential channel to report potential vulnerabilities.",
            recommendation="Create a SECURITY.md file explaining how to report vulnerabilities privately.",
            file_path="SECURITY.md",
        )


class ChangelogRule(HealthRule):
    """Checks whether a changelog file exists."""

    rule_id = "OSS005"
    category = Category.OPEN_SOURCE
    severity = Severity.LOW
    title = "Changelog exists"
    description = "Checks for a CHANGELOG.md documenting notable changes between releases."

    def evaluate(self, ctx: RepositoryContext) -> RuleEvaluation:
        changelog_path = ctx.find_first_matching(CHANGELOG_CANDIDATES)
        if changelog_path:
            return self.pass_result(f"Changelog detected ({changelog_path}).")

        return self.fail_result(
            message="No CHANGELOG.md file was found.",
            explanation="A changelog helps downstream consumers and contributors track new features, bug fixes, and breaking changes.",
            recommendation="Create a CHANGELOG.md following the 'Keep a Changelog' standard.",
            file_path="CHANGELOG.md",
        )
