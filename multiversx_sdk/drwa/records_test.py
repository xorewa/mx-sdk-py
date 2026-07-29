import pytest
import json

from multiversx_sdk.drwa.records import (
    AttestationRecord,
    AuthActionKind,
    AuthActionRecord,
    decode_holder_auditor_authorization_record,
    decode_holder_mirror_record,
    decode_holder_profile_record,
)


def test_decode_holder_mirror_record():
    body = (
        u64(7)
        + string("approved")
        + string("clear")
        + string("QIB")
        + string("SG")
        + u64(99)
        + boolean(True)
        + boolean(False)
        + boolean(False)
        + u64(4)
    )

    record = decode_holder_mirror_record(body)

    assert record.holder_policy_version == 7
    assert record.kyc_status == "approved"
    assert record.aml_status == "clear"
    assert record.investor_class == "QIB"
    assert record.jurisdiction_code == "SG"
    assert record.expiry_round == 99
    assert record.transfer_locked is True
    assert record.receive_locked is False
    assert record.auditor_authorized is False
    assert record.policy_version_evaluated == 4
    assert record.lock_until_round == 0
    assert record.travel_rule_attested is False
    assert record.sanctions_cleared is False
    assert record.sanctions_screening_cid == ""
    assert record.ubo_parent_entity == ""
    assert record.ownership_pct == 0


def test_decode_json_holder_mirror_record_with_extension_fields():
    body = json.dumps({
        "holder_policy_version": 7,
        "kyc_status": "approved",
        "aml_status": "clear",
        "investor_class": "QIB",
        "jurisdiction_code": "SG",
        "expiry_round": 99,
        "transfer_locked": True,
        "receive_locked": False,
        "auditor_authorized": True,
        "policy_version_evaluated": 4,
        "lock_until_round": 123,
        "travel_rule_attested": True,
        "sanctions_cleared": True,
        "sanctions_screening_cid": "cid:screening/123",
        "ubo_parent_entity": "entity:parent-1",
        "ownership_pct": 2500,
    }).encode("utf-8")

    record = decode_holder_mirror_record(body)

    assert record.holder_policy_version == 7
    assert record.kyc_status == "approved"
    assert record.aml_status == "clear"
    assert record.investor_class == "QIB"
    assert record.jurisdiction_code == "SG"
    assert record.expiry_round == 99
    assert record.transfer_locked is True
    assert record.receive_locked is False
    assert record.auditor_authorized is True
    assert record.policy_version_evaluated == 4
    assert record.lock_until_round == 123
    assert record.travel_rule_attested is True
    assert record.sanctions_cleared is True
    assert record.sanctions_screening_cid == "cid:screening/123"
    assert record.ubo_parent_entity == "entity:parent-1"
    assert record.ownership_pct == 2500


@pytest.mark.parametrize("invalid_value", [True, 12.5, []])
def test_decode_json_holder_mirror_record_rejects_non_integral_fields(invalid_value: object):
    body = json.dumps({
        "holder_policy_version": invalid_value,
        "kyc_status": "approved",
        "aml_status": "clear",
        "investor_class": "QIB",
        "jurisdiction_code": "SG",
        "expiry_round": 99,
    }).encode("utf-8")

    with pytest.raises(ValueError, match="invalid integer value"):
        decode_holder_mirror_record(body)


def test_decode_holder_profile_record():
    body = u64(3) + string("pending") + string("review") + string("ACCREDITED") + string("IN") + u64(44)

    record = decode_holder_profile_record(body)

    assert record.holder_profile_version == 3
    assert record.kyc_status == "pending"
    assert record.aml_status == "review"
    assert record.investor_class == "ACCREDITED"
    assert record.jurisdiction_code == "IN"
    assert record.expiry_round == 44


def test_decode_holder_auditor_authorization_record():
    record = decode_holder_auditor_authorization_record(u64(11) + boolean(True))

    assert record.holder_auditor_authorization_version == 11
    assert record.auditor_authorized is True


def test_decode_holder_mirror_record_rejects_trailing_bytes():
    body = (
        u64(1)
        + string("approved")
        + string("clear")
        + string("QIB")
        + string("SG")
        + u64(2)
        + boolean(False)
        + boolean(False)
        + boolean(False)
        + b"\xff"
    )

    with pytest.raises(ValueError, match="holder mirror record has 1 trailing bytes"):
        decode_holder_mirror_record(body)


def test_typed_attestation_and_auth_action_records():
    attestation = AttestationRecord(
        token_id="CARBON-123",
        subject=b"\x01" * 32,
        attestation_type="kyc",
        evidence_hash="hash-1",
        approved=True,
        attested_round=12,
    )
    action = AuthActionRecord(kind=AuthActionKind.CHANGE_QUORUM, new_quorum=3)

    assert attestation.token_id == "CARBON-123"
    assert action.kind == AuthActionKind.CHANGE_QUORUM


def u64(value: int) -> bytes:
    return value.to_bytes(8, "big")


def string(value: str) -> bytes:
    raw = value.encode("utf-8")
    return len(raw).to_bytes(4, "big") + raw


def boolean(value: bool) -> bytes:
    return b"\x01" if value else b"\x00"
