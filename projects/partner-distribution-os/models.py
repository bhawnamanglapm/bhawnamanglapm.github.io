"""Partner Distribution OS: data model (design, July 2026).

Six entities. Partner is the hub; every other record points back to it.
"""
from datetime import date
from enum import Enum

from pydantic import BaseModel


class PartnerType(str, Enum):
    INDIVIDUAL = "individual"
    NON_INDIVIDUAL = "non_individual"


class PartnerStatus(str, Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    ACTIVE = "active"
    SUSPENDED = "suspended"


class Partner(BaseModel):
    partner_id: str
    name: str
    partner_type: PartnerType
    phone: str
    email: str
    pan_or_reg_number: str  # PAN for individuals, registration number for entities
    status: PartnerStatus
    registered_at: date
    dedup_fingerprint: str  # hash of name + phone + PAN, used to catch duplicate onboarding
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
    is_active: bool  # False once expired; this is what blocks payouts


class Transaction(BaseModel):
    transaction_id: str
    partner_id: str  # -> Partner
    product_type: str  # e.g. "FD", "term insurance", "personal loan"
    amount: float
    customer_id: str
    transacted_at: date
    status: str  # completed / cancelled / lapsed


class Payout(BaseModel):
    payout_id: str
    partner_id: str  # -> Partner
    transaction_id: str  # -> Transaction
    commission_rate: float
    commission_amount: float
    payout_status: str  # pending / paid / clawed_back
    is_renewal: bool  # decides which commission rate applies


class FraudFlag(BaseModel):
    flag_id: str
    partner_id: str  # -> Partner
    flag_type: str  # duplicate_identity / payout_spike / expired_cert_activity
    severity: str  # low / medium / high
    detected_at: date
    related_transaction_id: str | None
    resolved: bool
