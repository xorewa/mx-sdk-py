from dataclasses import dataclass
from enum import Enum
import json
from typing import Optional


@dataclass(frozen=True)
class HolderMirrorRecord:
    holder_policy_version: int
    policy_version_evaluated: Optional[int]
    kyc_status: str
    aml_status: str
    investor_class: str
    jurisdiction_code: str
    expiry_round: int
    transfer_locked: bool
    receive_locked: bool
    auditor_authorized: bool
    lock_until_round: int = 0
    travel_rule_attested: bool = False
    sanctions_cleared: bool = False
    sanctions_screening_cid: str = ""
    ubo_parent_entity: str = ""
    ownership_pct: int = 0


@dataclass(frozen=True)
class HolderProfileRecord:
    holder_profile_version: int
    kyc_status: str
    aml_status: str
    investor_class: str
    jurisdiction_code: str
    expiry_round: int


@dataclass(frozen=True)
class HolderAuditorAuthorizationRecord:
    holder_auditor_authorization_version: int
    auditor_authorized: bool


@dataclass(frozen=True)
class AttestationRecord:
    token_id: str
    subject: bytes
    attestation_type: str
    evidence_hash: str
    approved: bool
    attested_round: int


class AuthActionKind(str, Enum):
    NOTHING = "nothing"
    UPDATE_CALLER_ADDRESS = "update_caller_address"
    ADD_SIGNER = "add_signer"
    REMOVE_SIGNER = "remove_signer"
    REPLACE_SIGNER = "replace_signer"
    CHANGE_QUORUM = "change_quorum"


@dataclass(frozen=True)
class AuthActionRecord:
    kind: AuthActionKind
    domain: str = ""
    new_address: bytes = b""
    new_signer: bytes = b""
    signer: bytes = b""
    old_signer: bytes = b""
    new_quorum: int = 0


@dataclass(frozen=True)
class AuthActionProposalRecord:
    created_round: int
    expiry_round: int
    timelock_rounds: int


@dataclass(frozen=True)
class AuthActionApprovalRecord:
    approvals: int
    quorum: int


def decode_holder_mirror_record(body: bytes) -> HolderMirrorRecord:
    if body.startswith(b"{"):
        parsed = json.loads(body.decode("utf-8"))
        return HolderMirrorRecord(
            holder_policy_version=_json_int(parsed.get("holder_policy_version", parsed.get("holderPolicyVersion"))),
            policy_version_evaluated=_json_optional_int(
                parsed.get("policy_version_evaluated", parsed.get("policyVersionEvaluated"))
            ),
            kyc_status=str(parsed.get("kyc_status", parsed.get("kycStatus", ""))),
            aml_status=str(parsed.get("aml_status", parsed.get("amlStatus", ""))),
            investor_class=str(parsed.get("investor_class", parsed.get("investorClass", ""))),
            jurisdiction_code=str(parsed.get("jurisdiction_code", parsed.get("jurisdictionCode", ""))),
            expiry_round=_json_int(parsed.get("expiry_round", parsed.get("expiryRound"))),
            transfer_locked=parsed.get("transfer_locked", parsed.get("transferLocked")) is True,
            receive_locked=parsed.get("receive_locked", parsed.get("receiveLocked")) is True,
            auditor_authorized=parsed.get("auditor_authorized", parsed.get("auditorAuthorized")) is True,
            lock_until_round=_json_int(parsed.get("lock_until_round", parsed.get("lockUntilRound"))),
            travel_rule_attested=parsed.get("travel_rule_attested", parsed.get("travelRuleAttested")) is True,
            sanctions_cleared=parsed.get("sanctions_cleared", parsed.get("sanctionsCleared")) is True,
            sanctions_screening_cid=str(
                parsed.get("sanctions_screening_cid", parsed.get("sanctionsScreeningCid", ""))
            ),
            ubo_parent_entity=str(parsed.get("ubo_parent_entity", parsed.get("uboParentEntity", ""))),
            ownership_pct=_json_int(parsed.get("ownership_pct", parsed.get("ownershipPct"))),
        )

    cursor = _RecordCursor(body)
    record = HolderMirrorRecord(
        holder_policy_version=cursor.read_u64("holderPolicyVersion"),
        kyc_status=cursor.read_string("kycStatus"),
        aml_status=cursor.read_string("amlStatus"),
        investor_class=cursor.read_string("investorClass"),
        jurisdiction_code=cursor.read_string("jurisdictionCode"),
        expiry_round=cursor.read_u64("expiryRound"),
        transfer_locked=cursor.read_bool("transferLocked"),
        receive_locked=cursor.read_bool("receiveLocked"),
        auditor_authorized=cursor.read_bool("auditorAuthorized"),
        policy_version_evaluated=None,
    )
    if cursor.remaining() == 8:
        object.__setattr__(
            record,
            "policy_version_evaluated",
            cursor.read_u64("policyVersionEvaluated"),
        )
    cursor.assert_exhausted("holder mirror record")
    return record


def _json_int(value: object) -> int:
    if value is None:
        return 0
    if isinstance(value, bool):
        raise ValueError(f"invalid integer value {value}")
    # JSON number fields emitted by the API are integers or decimal strings.
    # A float would silently truncate, which is unsafe for versions, rounds,
    # and ownership basis points.
    if isinstance(value, (int, str)):
        return int(value)
    raise ValueError(f"invalid integer value {value}")


def _json_optional_int(value: object) -> Optional[int]:
    if value is None:
        return None
    return _json_int(value)


def decode_holder_profile_record(body: bytes) -> HolderProfileRecord:
    cursor = _RecordCursor(body)
    record = HolderProfileRecord(
        holder_profile_version=cursor.read_u64("holderProfileVersion"),
        kyc_status=cursor.read_string("kycStatus"),
        aml_status=cursor.read_string("amlStatus"),
        investor_class=cursor.read_string("investorClass"),
        jurisdiction_code=cursor.read_string("jurisdictionCode"),
        expiry_round=cursor.read_u64("expiryRound"),
    )
    cursor.assert_exhausted("holder profile record")
    return record


def decode_holder_auditor_authorization_record(body: bytes) -> HolderAuditorAuthorizationRecord:
    cursor = _RecordCursor(body)
    record = HolderAuditorAuthorizationRecord(
        holder_auditor_authorization_version=cursor.read_u64("holderAuditorAuthorizationVersion"),
        auditor_authorized=cursor.read_bool("auditorAuthorized"),
    )
    cursor.assert_exhausted("holder auditor authorization record")
    return record


class _RecordCursor:
    def __init__(self, body: bytes):
        self.body = body
        self.offset = 0

    def remaining(self) -> int:
        return len(self.body) - self.offset

    def read_u64(self, field: str) -> int:
        self._require(8, field)
        value = int.from_bytes(self.body[self.offset:self.offset + 8], "big")
        self.offset += 8
        return value

    def read_string(self, field: str) -> str:
        self._require(4, f"{field} length")
        length = int.from_bytes(self.body[self.offset:self.offset + 4], "big")
        self.offset += 4
        self._require(length, field)
        value = self.body[self.offset:self.offset + length].decode("utf-8")
        self.offset += length
        return value

    def read_bool(self, field: str) -> bool:
        self._require(1, field)
        raw = self.body[self.offset]
        self.offset += 1
        if raw == 0:
            return False
        if raw == 1:
            return True
        raise ValueError(f"{field}: invalid bool byte {raw}")

    def assert_exhausted(self, label: str) -> None:
        if self.remaining() != 0:
            raise ValueError(f"{label} has {self.remaining()} trailing bytes")

    def _require(self, size: int, field: str) -> None:
        if self.remaining() < size:
            raise ValueError(f"{field}: expected {size} bytes, got {self.remaining()}")
