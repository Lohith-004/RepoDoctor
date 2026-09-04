"""Rule registry and default rule suite."""

from __future__ import annotations

from repodoctor.rules.base import HealthRule, RuleEvaluation
from repodoctor.rules.documentation import (
    ReadmeContentRule,
    ReadmeExistsRule,
    ReadmeUsageRule,
)
from repodoctor.rules.github import (
    CIWorkflowRule,
    GitHubDirectoryRule,
    IssueTemplatesRule,
    WorkflowStructureRule,
)
from repodoctor.rules.hygiene import (
    BuildArtifactsRule,
    TemporaryFilesRule,
)
from repodoctor.rules.opensource import (
    ChangelogRule,
    CodeOfConductRule,
    ContributingGuideRule,
    LicenseExistsRule,
    SecurityPolicyRule,
)
from repodoctor.rules.project import (
    GitignoreRule,
    PackageLayoutRule,
    PyprojectTomlRule,
)
from repodoctor.rules.security import (
    GitignoreSecretsRule,
    SecretFilesRule,
    SecurityDisclaimerRule,
)
from repodoctor.rules.testing import (
    TestConfigurationRule,
    TestFilesRule,
    TestsDirectoryRule,
)

DEFAULT_RULE_CLASSES: list[type[HealthRule]] = [
    # Documentation
    ReadmeExistsRule,
    ReadmeContentRule,
    ReadmeUsageRule,
    # Open Source
    LicenseExistsRule,
    ContributingGuideRule,
    CodeOfConductRule,
    SecurityPolicyRule,
    ChangelogRule,
    # Testing
    TestsDirectoryRule,
    TestFilesRule,
    TestConfigurationRule,
    # Project Structure
    GitignoreRule,
    PyprojectTomlRule,
    PackageLayoutRule,
    # GitHub Automation
    GitHubDirectoryRule,
    CIWorkflowRule,
    WorkflowStructureRule,
    IssueTemplatesRule,
    # Security
    SecretFilesRule,
    GitignoreSecretsRule,
    SecurityDisclaimerRule,
    # Hygiene
    TemporaryFilesRule,
    BuildArtifactsRule,
]


def get_default_rules() -> list[HealthRule]:
    """Instantiate and return fresh instances of all default health rules."""
    return [rule_cls() for rule_cls in DEFAULT_RULE_CLASSES]


def get_rule_by_id(rule_id: str) -> HealthRule | None:
    """Find and instantiate a rule by its rule_id."""
    for rule_cls in DEFAULT_RULE_CLASSES:
        if rule_cls.rule_id == rule_id:
            return rule_cls()
    return None
