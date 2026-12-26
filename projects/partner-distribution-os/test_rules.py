"""Run with: pip install pydantic pytest && pytest"""
from datetime import date

from models import ComplianceRecord, Partner, PartnerStatus as S, ReasonCode
from rules import can_change_status, duplicate_check, transaction_block

EXPIRY = date(2026, 12, 20)


def partner(**changes):
    base = dict(partner_id="P1", name="Aneeta Deshmukh", partner_type="individual", phone="+91 90000 00001",
                email="a@example.com", pan_or_reg_number="AAAAA0000A", region="West", status="active",
                registered_at=date(2026, 1, 5), risk_score=0.1)
    return Partner(**{**base, **changes})


def cert(expiry=EXPIRY):
    return ComplianceRecord(record_id="C1", partner_id="P1", certification_type="Product training",
                            issued_date=date(2026, 1, 1), expiry_date=expiry)


def test_spelling_change_does_not_hide_a_duplicate():
    assert duplicate_check(partner(name="Anita Deshmukh", phone="9000000001", pan_or_reg_number="aaaaa 0000a"), partner()) == "duplicate"


def test_same_pan_with_a_new_phone_is_a_duplicate():
    assert duplicate_check(partner(phone="9000000002"), partner()) == "duplicate"


def test_shared_phone_goes_to_review():
    assert duplicate_check(partner(pan_or_reg_number="BBBBB1111B"), partner()) == "review"


def test_same_name_alone_is_clear():
    assert duplicate_check(partner(pan_or_reg_number="BBBBB1111B", phone="9000000002"), partner()) == "clear"


def test_rejected_applicant_can_apply_again():
    assert duplicate_check(partner(), partner(status="rejected")) == "clear"


def test_lapse_blocks_at_once_even_if_status_is_still_active():
    assert transaction_block(partner(), [cert()], EXPIRY) is None
    assert transaction_block(partner(), [cert()], date(2026, 12, 21)) == ReasonCode.CERT_EXPIRED


def test_missing_certificate_and_inactive_partner_are_blocked():
    assert transaction_block(partner(), [], EXPIRY) == ReasonCode.CERT_MISSING
    assert transaction_block(partner(status="suspended"), [cert()], EXPIRY) == ReasonCode.PARTNER_NOT_ACTIVE


def test_suspended_partner_returns_only_with_a_new_certificate():
    today, p = date(2026, 12, 26), partner(status="suspended")
    assert not can_change_status(p, S.ACTIVE, [cert()], today)
    assert can_change_status(p, S.ACTIVE, [cert(), cert(date(2027, 12, 25))], today)


def test_steps_cannot_be_skipped():
    assert not can_change_status(partner(status="pending"), S.ACTIVE, [cert()], EXPIRY)
    assert not can_change_status(partner(status="rejected"), S.VERIFIED, [cert()], EXPIRY)
