from app.models.verification import (RuleResult, RuleStatus, Severity, VerificationStatus)
from app.verification.scoring import (ScoringEngine)


def create_rule(status: RuleStatus, weight: float = 1.0, severity: Severity = Severity.INFO) -> RuleResult:
    return RuleResult(
        rule_id = "TEST-001",
        rule_name = "Test Rule",
        status = status,
        severity = severity,
        message = "Test result",
        weight = weight
    )


def test_perfect_score():
    engine = ScoringEngine()

    results = [
        create_rule(RuleStatus.PASSED),
        create_rule(RuleStatus.PASSED)
    ]
    assert engine.calculate(results) == 100.0


def test_weighted_score():
    engine = ScoringEngine()

    results = [
        create_rule(RuleStatus.PASSED, weight = 3),
        create_rule(RuleStatus.FAILED, weight = 1)
    ]
    assert engine.calculate(results) == 75.0


def test_warning_score():
    engine = ScoringEngine()
    results = [create_rule(RuleStatus.WARNING)]
    assert engine.calculate(results) == 50.0


def test_critical_failure():
    engine = ScoringEngine()
    results = [
        create_rule(RuleStatus.PASSED, weight = 10),
        create_rule(RuleStatus.FAILED, weight = 1, severity = Severity.CRITICAL)
    ]
    assert engine.classify(results) == (VerificationStatus.INVALID)

def test_empty_results():
    engine = ScoringEngine()
    assert engine.calculate([]) is None
    assert engine.classify([]) == (VerificationStatus.INSUFFICIENT_DATA)


def test_skipped_rule():
    engine = ScoringEngine()
    results = [
        create_rule(RuleStatus.PASSED),
        create_rule(RuleStatus.SKIPPED)
    ]
    assert engine.calculate(results) == 100.0
    assert engine.classify(results) == (VerificationStatus.NEEDS_REVIEW)