"""Partner Distribution OS: data model, v2 (July 2026, updated December 2026).

Seven entities. Partner is the hub; every other record points back to it.
"""
from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel


class PartnerType(str, Enum):
    INDIVIDUAL = "individual"
    NON_INDIVIDUAL = "non_individual"


class PartnerStatus(str, Enum):
    PENDING = "pending"
    REJECTED = "rejected"
    VERIFIED = "verified"
    ACTIVE = "active"
    SUSPENDED = "suspended"


class ReasonCode(str, Enum):
    CERT_EXPIRED = "cert_expired"
    CERT_MISSING = "cert_missing"
    PARTNER_NOT_ACTIVE = "partner_not_active"
    DUPLICATE_PARTNER = "duplicate_partner"
    VERIFICATION_FAILED = "verification_failed"
    FRAUD_REVIEW = "fraud_review"


class PayoutStatus(str, Enum):
    PENDING = "pending"
    HELD = "held"  # earned, but waiting for the partner to be cleared
    PAID = "paid"
    REJECTED = "rejected"
    CLAWED_BACK = "clawed_back"


class Partner(BaseModel):
    partner_id: str
    name: str
    partner_type: PartnerType
    phone: str
    email: str
    pan_or_reg_number: str  # PAN for individuals, registration number for entities
    region: str
    status: PartnerStatus
    registered_at: date
    risk_score: float  # 0 to 1, feeds the approval decision


class VerificationRecord(BaseModel):
    record_id: str
    partner_id: str  # -> Partner
    document_type: str  # PAN, Aadhaar, GST, etc.
    verification_status: str  # verified / failed / pending
    verified_at: date | None
    notes: str | None


class ComplianceRecord(BaseModel):
    record_id: str
    partner_id: str  # -> Partner
    certification_type: str  # e.g. IRDAI POSP certificate, product training
    issued_date: date
    expiry_date: date
    # No is_active flag: validity is worked out from the dates, so it can never be out of date


class Transaction(BaseModel):
    transaction_id: str
    partner_id: str  # -> Partner
    product_type: str  # e.g. "FD", "term insurance", "personal loan"
    amount: float
    customer_id: str
    transacted_at: date
    status: str  # completed / cancelled / lapsed / blocked
    reason_code: ReasonCode | None = None  # set when blocked


class Payout(BaseModel):
    payout_id: str
    partner_id: str  # -> Partner
    transaction_id: str  # -> Transaction
    commission_rate: float
    commission_amount: float
    payout_status: PayoutStatus
    reason_code: ReasonCode | None = None  # set when held or rejected
    is_renewal: bool  # decides which commission rate applies


class FraudFlag(BaseModel):
    flag_id: str
    partner_id: str  # -> Partner
    flag_type: str  # duplicate_identity / payout_spike / expired_cert_activity
    severity: str  # low / medium / high
    detected_at: date
    related_transaction_id: str | None
    resolved: bool


class StatusChange(BaseModel):
    """One row for every change of partner status, so there is always an answer to 'who did this, and why?'"""

    change_id: str
    partner_id: str  # -> Partner
    from_status: PartnerStatus
    to_status: PartnerStatus
    changed_at: datetime
    changed_by: str  # "system" or an admin's ID
    reason: str
