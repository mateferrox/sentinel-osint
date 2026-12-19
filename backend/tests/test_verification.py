from app.models.search import (Platform, SocialProfile)
from app.models.verification import (VerificationStatus, RuleStatus)
from app.services.evidence_service import (EvidenceService)
from app.services.normalization_service import (NormalizationService)
from app.services.verification_service import (VerificationService)

def create_lab_evidence():
    original = SocialProfile(
        platform = Platform.INSTAGRAM,
        username = "@sentinel_lab",
        display_name = "   Sentinel Lab  ",
        url = "https://example.com/demo",
        source = "synthetic_lab_dataset"
    )

    normalized = (NormalizationService().normalize_profile(original))

    return EvidenceService().create_evidence(original, normalized)


def test_valid_evidence():
    evidence = create_lab_evidence()
    report = (VerificationService().verify_evidence(evidence))
    
    assert report.status == VerificationStatus.VALID
    assert report.quality_score == 100.0
    assert len(report.rules) == 4
    assert report.requires_human_review is True


def test_tampered_evidence():
    evidence = create_lab_evidence()
    evidence.raw_data["username"] = "modified"

    report = (VerificationService().verify_evidence(evidence))
    assert report.status == VerificationStatus.INVALID

    integrity = next(
        rule
        for rule in report.rules
        if rule.rule_id == "INT-001"
    )
    assert integrity.status == RuleStatus.FAILED


def test_inconsistent_evidence():
    evidence = create_lab_evidence()
    evidence.normalized_data["url"] = ("https://example.com/modified")

    report = (VerificationService().verify_evidence(evidence))
    assert report.status == (VerificationStatus.NEEDS_REVIEW)


def test_unknown_source():
    evidence = create_lab_evidence()
    evidence.source = "unknown_service"

    report = (VerificationService().verify_evidence(evidence))
    assert report.status == (VerificationStatus.NEEDS_REVIEW)


def test_invalid_structure():
    evidence = create_lab_evidence()
    evidence.raw_data["username"] = ""
    evidence.content_hash = (
        EvidenceService.calculate_hash(evidence.raw_data)
    )

    report = (VerificationService().verify_evidence(evidence))

    structure = next(
        rule
        for rule in report.rules
        if rule.rule_id == "STR-001"
    )

    assert structure.status == RuleStatus.FAILED