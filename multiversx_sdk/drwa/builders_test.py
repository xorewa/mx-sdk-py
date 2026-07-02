from multiversx_sdk.core import Address
from multiversx_sdk.drwa.builders import (
    DrwaSyncOperation,
    SYNC_CALLER_DOMAIN_AUTH_ADMIN,
    SYNC_CALLER_DOMAIN_POLICY_REGISTRY,
    SYNC_OPERATION_AUTHORIZED_CALLER_UPDATE,
    SYNC_OPERATION_TOKEN_POLICY,
    build_accept_auditor_data,
    build_attach_asset_legal_custody_pack_data,
    build_initiate_wind_down_data,
    build_register_asset_data,
    build_register_identity_commitment_data,
    build_register_identity_data,
    build_revoke_attestation_data,
    build_revoke_auditor_data,
    build_set_policy_registry_address_data,
    build_set_token_policy_data,
    build_set_auditor_data,
    build_sync_envelope_payload,
    build_sync_hook_payload,
    build_sync_holder_compliance_data,
    build_update_compliance_status_data,
    new_authorized_caller_update_sync_operation,
    new_holder_mirror_sync_operation,
)


def _list_bytes_hex(values: list[str]) -> str:
    payload = bytearray()
    payload.extend(len(values).to_bytes(4, "big"))

    for value in values:
        encoded = value.encode("utf-8")
        payload.extend(len(encoded).to_bytes(4, "big"))
        payload.extend(encoded)

    return bytes(payload).hex()


def test_build_register_asset_data():
    data = build_register_asset_data(
        token_id="ABC-123",
        carrier_type="depositary",
        asset_class="bond",
        policy_id="POLICY-1",
    )

    assert (
        data
        == "registerAsset@4142432d313233@6465706f736974617279@626f6e64@504f4c4943592d31"
    )


def test_build_set_policy_registry_address_data():
    policy_registry = Address.new_from_hex("06" * 32)

    data = build_set_policy_registry_address_data(policy_registry)

    assert data == "setPolicyRegistryAddress@" + ("06" * 32)


def test_build_sync_holder_compliance_data():
    holder = Address.new_from_hex("01" * 32)

    data = build_sync_holder_compliance_data(
        token_id="ABC-123",
        holder=holder,
        kyc_status="PASS",
        aml_status="OK",
        investor_class="PRO",
        jurisdiction_code="IN",
        expiry_round=0,
        transfer_locked=True,
        receive_locked=False,
        auditor_authorized=True,
    )

    assert (
        data
        == "syncHolderCompliance@4142432d313233@"
        + ("01" * 32)
        + "@50415353@4f4b@50524f@494e@00@01@00@01"
    )


def test_build_set_token_policy_data():
    data = build_set_token_policy_data(
        token_id="ABC-123",
        drwa_enabled=True,
        global_pause=False,
        strict_auditor_mode=True,
        metadata_protection_enabled=False,
        allowed_investor_classes=["QIB", "ACCREDITED"],
        allowed_jurisdictions=["SG", "US"],
    )

    assert (
        data
        == "setTokenPolicy@4142432d313233@01@00@01@00"
        f"@{_list_bytes_hex(['QIB', 'ACCREDITED'])}@{_list_bytes_hex(['SG', 'US'])}"
    )
    assert len(data.split("@")) == 8


def test_build_set_token_policy_data_with_empty_allow_lists():
    data = build_set_token_policy_data(
        token_id="ABC-123",
        drwa_enabled=False,
        global_pause=False,
        strict_auditor_mode=False,
        metadata_protection_enabled=False,
        allowed_investor_classes=[],
        allowed_jurisdictions=[],
    )

    assert (
        data
        == "setTokenPolicy@4142432d313233@00@00@00@00"
        f"@{_list_bytes_hex([])}@{_list_bytes_hex([])}"
    )
    assert len(data.split("@")) == 8


def test_build_register_identity_data():
    subject = Address.new_from_hex("02" * 32)
    data = build_register_identity_data(
        subject=subject,
        legal_name="Acme Ltd",
        jurisdiction_code="IN",
        registration_number="REG-9",
        entity_type="COMPANY",
    )

    assert (
        data
        == "registerIdentity@"
        + ("02" * 32)
        + "@41636d65204c7464@494e@5245472d39@434f4d50414e59"
    )


def test_build_register_identity_commitment_data():
    subject = Address.new_from_hex("02" * 32)
    identity_ref_hash = bytes([0x11]) * 32

    data = build_register_identity_commitment_data(
        subject=subject,
        identity_ref_hash=identity_ref_hash,
        jurisdiction_code="IN",
        entity_type="COMPANY",
    )

    assert (
        data
        == "registerIdentityCommitment@"
        + ("02" * 32)
        + "@"
        + identity_ref_hash.hex()
        + "@494e@434f4d50414e59"
    )


def test_build_register_identity_commitment_data_rejects_short_hash():
    subject = Address.new_from_hex("02" * 32)

    try:
        build_register_identity_commitment_data(subject, b"short", "IN", "COMPANY")
        assert False
    except ValueError as error:
        assert str(error) == "identity_ref_hash must be 32 bytes"


def test_build_attach_asset_legal_custody_pack_data():
    valuation_authority = Address.new_from_hex("06" * 32)
    legal_pack_hash = bytes([0x21]) * 32
    custody_hash = bytes([0x22]) * 32
    insurance_hash = bytes([0x23]) * 32
    redemption_hash = bytes([0x24]) * 32
    state_hash = bytes([0x25]) * 32

    data = build_attach_asset_legal_custody_pack_data(
        token_id="ABC-123",
        legal_pack_hash=legal_pack_hash,
        custody_attestation_hash=custody_hash,
        insurance_ref_hash=insurance_hash,
        valuation_authority=valuation_authority,
        redemption_terms_hash=redemption_hash,
        asset_state_proof_hash=state_hash,
    )

    assert (
        data
        == "attachAssetLegalCustodyPack@4142432d313233@"
        + legal_pack_hash.hex()
        + "@"
        + custody_hash.hex()
        + "@"
        + insurance_hash.hex()
        + "@"
        + ("06" * 32)
        + "@"
        + redemption_hash.hex()
        + "@"
        + state_hash.hex()
    )


def test_build_attach_asset_legal_custody_pack_data_rejects_short_hash():
    valuation_authority = Address.new_from_hex("06" * 32)

    try:
        build_attach_asset_legal_custody_pack_data(
            token_id="ABC-123",
            legal_pack_hash=b"short",
            custody_attestation_hash=bytes([0x22]) * 32,
            insurance_ref_hash=bytes([0x23]) * 32,
            valuation_authority=valuation_authority,
            redemption_terms_hash=bytes([0x24]) * 32,
            asset_state_proof_hash=bytes([0x25]) * 32,
        )
        assert False
    except ValueError as error:
        assert str(error) == "legal_pack_hash must be 32 bytes"


def test_build_update_compliance_status_data():
    subject = Address.new_from_hex("03" * 32)
    data = build_update_compliance_status_data(
        subject=subject,
        kyc_status="PASS",
        aml_status="OK",
        investor_class="PRO",
        expiry_round=1,
    )

    assert (
        data
        == "updateComplianceStatus@"
        + ("03" * 32)
        + "@50415353@4f4b@50524f@01"
    )


def test_build_attestation_and_auditor_variants():
    subject = Address.new_from_hex("04" * 32)
    auditor = Address.new_from_hex("05" * 32)

    assert build_revoke_attestation_data("ABC-123", subject) == (
        "revokeAttestation@4142432d313233@" + ("04" * 32)
    )

    assert build_set_auditor_data(auditor) == "setAuditor@" + ("05" * 32)
    assert build_accept_auditor_data() == "acceptAuditor"
    assert build_revoke_auditor_data() == "revokeAuditor"
    assert build_initiate_wind_down_data("ABC-123") == "initiateWindDown@4142432d313233"


def test_build_sync_envelope_payload():
    payload = build_sync_envelope_payload(
        SYNC_CALLER_DOMAIN_POLICY_REGISTRY,
        [
            DrwaSyncOperation(
                operation_type=SYNC_OPERATION_TOKEN_POLICY,
                token_id="TOK-aabbcc",
                version=1,
                body=b"{}",
            )
        ],
    )

    assert int.from_bytes(payload[0:2], "big") == 1
    assert payload[2] == 0
    assert payload[3] == 0
    assert payload[8:18] == b"TOK-aabbcc"
    assert int.from_bytes(payload[18:22], "big") == 32
    assert payload[22:54] == bytes(32)
    assert int.from_bytes(payload[54:62], "big") == 1
    assert payload[66:68] == b"{}"


def test_build_sync_hook_payload():
    operations = [
        DrwaSyncOperation(
            operation_type=SYNC_OPERATION_AUTHORIZED_CALLER_UPDATE,
            token_id=SYNC_CALLER_DOMAIN_POLICY_REGISTRY,
            version=1,
            body=b"0123456789abcdef",
        )
    ]
    hook_payload = build_sync_hook_payload(SYNC_CALLER_DOMAIN_AUTH_ADMIN, operations)
    canonical = build_sync_envelope_payload(SYNC_CALLER_DOMAIN_AUTH_ADMIN, operations)

    assert hook_payload[32:] == canonical


def test_typed_sync_operation_helpers():
    mirror = new_holder_mirror_sync_operation("TOK-1", b"holder", 7, b"{}")
    assert mirror.operation_type == "holder_mirror"
    assert mirror.token_id == "TOK-1"
    assert mirror.holder == b"holder"
    assert mirror.version == 7

    auth = new_authorized_caller_update_sync_operation(
        SYNC_CALLER_DOMAIN_POLICY_REGISTRY, 2, b"abcd"
    )
    assert auth.operation_type == SYNC_OPERATION_AUTHORIZED_CALLER_UPDATE
    assert auth.token_id == SYNC_CALLER_DOMAIN_POLICY_REGISTRY
    assert auth.holder == b""
