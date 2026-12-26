"""The rules behind the December 2026 fixes. A specification that runs, not a product."""
import re
from datetime import date

from models import ComplianceRecord, Partner, PartnerStatus as S, ReasonCode

ALLOWED = {
    S.PENDING: {S.VERIFIED, S.REJECTED},
    S.VERIFIED: {S.ACTIVE, S.REJECTED},
    S.ACTIVE: {S.SUSPENDED},
    S.SUSPENDED: {S.ACTIVE},
    S.REJECTED: set(),  # final: the person applies again
}


def clean_id(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def clean_phone(value: str) -> str:
    return re.sub(r"\D", "", value)[-10:]  # Indian mobile number without the country code


def duplicate_check(new: Partner, existing: Partner) -> str:
    """Compare PAN and phone separately. The name never decides the result."""
    if existing.status == S.REJECTED:
        return "clear"  # someone who was turned down can apply again
    if clean_id(new.pan_or_reg_number) == clean_id(existing.pan_or_reg_number):
        return "duplicate"  # cannot be approved as a new partner
    if clean_phone(new.phone) == clean_phone(existing.phone):
        return "review"  # may be a shared family or office number
    return "clear"


def has_valid_certificate(partner_id: str, records: list[ComplianceRecord], on: date) -> bool:
    """A certificate still counts on its expiry date, and stops the day after."""
    return any(r.partner_id == partner_id and r.issued_date <= on <= r.expiry_date for r in records)


def can_change_status(partner: Partner, to: S, records: list[ComplianceRecord], on: date) -> bool:
    if to not in ALLOWED[partner.status]:
        return False
    return to != S.ACTIVE or has_valid_certificate(partner.partner_id, records, on)


def transaction_block(partner: Partner, records: list[ComplianceRecord], on: date) -> ReasonCode | None:
    """Runs on every transaction, so a lapse blocks at once and not at the next daily check."""
    own = [r for r in records if r.partner_id == partner.partner_id]
    if not own:
        return ReasonCode.CERT_MISSING
    if not has_valid_certificate(partner.partner_id, own, on):
        return ReasonCode.CERT_EXPIRED
    if partner.status != S.ACTIVE:
        return ReasonCode.PARTNER_NOT_ACTIVE
    return None
