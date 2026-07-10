from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from Cryptodome.Hash import keccak
from multiversx_sdk.core import Address
from multiversx_sdk.core.constants import ARGS_SEPARATOR


SYNC_CALLER_DOMAIN_POLICY_REGISTRY = "policy_registry"
SYNC_CALLER_DOMAIN_ASSET_MANAGER = "asset_manager"
SYNC_CALLER_DOMAIN_IDENTITY_REGISTRY = "identity_registry"
SYNC_CALLER_DOMAIN_ATTESTATION = "attestation"
SYNC_CALLER_DOMAIN_RECOVERY_ADMIN = "recovery_admin"
SYNC_CALLER_DOMAIN_AUTH_ADMIN = "auth_admin"

SYNC_OPERATION_TOKEN_POLICY = "token_policy"
SYNC_OPERATION_ASSET_RECORD = "asset_record"
SYNC_OPERATION_HOLDER_MIRROR = "holder_mirror"
SYNC_OPERATION_HOLDER_PROFILE = "holder_profile"
SYNC_OPERATION_HOLDER_AUDITOR_AUTHORIZATION = "holder_auditor_authorization"
SYNC_OPERATION_HOLDER_MIRROR_DELETE = "holder_mirror_delete"
SYNC_OPERATION_AUTHORIZED_CALLER_UPDATE = "authorized_caller_update"
SYNC_ENVELOPE_SCHEMA_VERSION = 1


@dataclass(frozen=True)
class DrwaSyncOperation:
    operation_type: str
    token_id: str
    holder: bytes = b""
    version: int = 0
    body: bytes = b""


def new_token_policy_sync_operation(token_id: str, version: int, body: bytes) -> DrwaSyncOperation:
    return DrwaSyncOperation(
        operation_type=SYNC_OPERATION_TOKEN_POLICY,
        token_id=token_id,
        version=version,
        body=body,
    )


def new_asset_record_sync_operation(token_id: str, version: int, body: bytes) -> DrwaSyncOperation:
    return DrwaSyncOperation(
        operation_type=SYNC_OPERATION_ASSET_RECORD,
        token_id=token_id,
        version=version,
        body=body,
    )


def new_holder_mirror_sync_operation(
    token_id: str, holder: bytes, version: int, body: bytes
) -> DrwaSyncOperation:
    return DrwaSyncOperation(
        operation_type=SYNC_OPERATION_HOLDER_MIRROR,
        token_id=token_id,
        holder=holder,
        version=version,
        body=body,
    )


def new_holder_profile_sync_operation(holder: bytes, version: int, body: bytes) -> DrwaSyncOperation:
    return DrwaSyncOperation(
        operation_type=SYNC_OPERATION_HOLDER_PROFILE,
        token_id="",
        holder=holder,
        version=version,
        body=body,
    )


def new_holder_auditor_authorization_sync_operation(
    token_id: str, holder: bytes, version: int, body: bytes
) -> DrwaSyncOperation:
    return DrwaSyncOperation(
        operation_type=SYNC_OPERATION_HOLDER_AUDITOR_AUTHORIZATION,
        token_id=token_id,
        holder=holder,
        version=version,
        body=body,
    )


def new_authorized_caller_update_sync_operation(
    domain: str, version: int, body: bytes
) -> DrwaSyncOperation:
    return DrwaSyncOperation(
        operation_type=SYNC_OPERATION_AUTHORIZED_CALLER_UPDATE,
        token_id=domain,
        version=version,
        body=body,
    )


def _join(parts: Iterable[str]) -> str:
    return ARGS_SEPARATOR.join(parts)


def _string_arg(value: str) -> str:
    return value.encode("utf-8").hex()


def _address_arg(value: Address) -> str:
    return value.to_hex()


def _bytes32_arg(value: bytes, name: str) -> str:
    if len(value) != 32:
        raise ValueError(f"{name} must be 32 bytes")

    return value.hex()


def _bool_arg(value: bool) -> str:
    return "01" if value else "00"


def _big_int_arg(value: int) -> str:
    if value < 0:
        raise ValueError("value must be non-negative")
    size = max(1, (value.bit_length() + 7) // 8)
    return value.to_bytes(size, "big").hex()


def _caller_tag(caller_domain: str) -> int:
    mapping = {
        SYNC_CALLER_DOMAIN_POLICY_REGISTRY: 0,
        SYNC_CALLER_DOMAIN_ASSET_MANAGER: 1,
        SYNC_CALLER_DOMAIN_IDENTITY_REGISTRY: 2,
        SYNC_CALLER_DOMAIN_ATTESTATION: 3,
        SYNC_CALLER_DOMAIN_RECOVERY_ADMIN: 4,
        SYNC_CALLER_DOMAIN_AUTH_ADMIN: 5,
    }
    return mapping[caller_domain]


def _operation_tag(operation_type: str) -> int:
    mapping = {
        SYNC_OPERATION_TOKEN_POLICY: 0,
        SYNC_OPERATION_ASSET_RECORD: 1,
        SYNC_OPERATION_HOLDER_MIRROR: 2,
        SYNC_OPERATION_HOLDER_PROFILE: 3,
        SYNC_OPERATION_HOLDER_AUDITOR_AUTHORIZATION: 4,
        SYNC_OPERATION_HOLDER_MIRROR_DELETE: 5,
        SYNC_OPERATION_AUTHORIZED_CALLER_UPDATE: 6,
    }
    return mapping[operation_type]


def _serialized_holder(operation: DrwaSyncOperation) -> bytes:
    if operation.operation_type in {
        SYNC_OPERATION_TOKEN_POLICY,
        SYNC_OPERATION_ASSET_RECORD,
        SYNC_OPERATION_AUTHORIZED_CALLER_UPDATE,
    }:
        return bytes(32)

    return operation.holder


def _length_prefixed(value: bytes) -> bytes:
    return len(value).to_bytes(4, "big") + value


def _list_bytes_arg(values: list[str]) -> str:
    payload = bytearray()
    payload.extend(len(values).to_bytes(4, "big"))

    for value in values:
        payload.extend(_length_prefixed(value.encode("utf-8")))

    return bytes(payload).hex()


def build_register_asset_data(
    token_id: str,
    carrier_type: str,
    asset_class: str,
) -> str:
    return _join(
        [
            "registerAsset",
            _string_arg(token_id),
            _string_arg(carrier_type),
            _string_arg(asset_class),
        ]
    )


def build_set_policy_registry_address_data(policy_registry: Address) -> str:
    return _join(["setPolicyRegistryAddress", _address_arg(policy_registry)])


def build_set_token_policy_data(
    token_id: str,
    drwa_enabled: bool,
    global_pause: bool,
    strict_auditor_mode: bool,
    metadata_protection_enabled: bool,
    allowed_investor_classes: list[str],
    allowed_jurisdictions: list[str],
    travel_rule_required: bool = False,
    sanctions_screening_enabled: bool = False,
) -> str:
    return _join(
        [
            "setTokenPolicy",
            _string_arg(token_id),
            _bool_arg(drwa_enabled),
            _bool_arg(global_pause),
            _bool_arg(strict_auditor_mode),
            _bool_arg(metadata_protection_enabled),
            _list_bytes_arg(allowed_investor_classes),
            _list_bytes_arg(allowed_jurisdictions),
            _bool_arg(travel_rule_required),
            _bool_arg(sanctions_screening_enabled),
        ]
    )


def build_sync_envelope_payload(caller_domain: str, operations: list[DrwaSyncOperation]) -> bytes:
    payload = bytearray()
    payload.extend(SYNC_ENVELOPE_SCHEMA_VERSION.to_bytes(2, "big"))
    payload.append(_caller_tag(caller_domain))

    for operation in operations:
        payload.append(_operation_tag(operation.operation_type))
        payload.extend(_length_prefixed(operation.token_id.encode("utf-8")))
        payload.extend(_length_prefixed(_serialized_holder(operation)))
        payload.extend(operation.version.to_bytes(8, "big"))
        payload.extend(_length_prefixed(operation.body))

    return bytes(payload)


def build_sync_hook_payload(caller_domain: str, operations: list[DrwaSyncOperation]) -> bytes:
    canonical = build_sync_envelope_payload(caller_domain, operations)
    payload_hash = keccak.new(digest_bits=256).update(canonical).digest()
    return payload_hash + canonical


def build_sync_holder_compliance_data(
    token_id: str,
    holder: Address,
    kyc_status: str,
    aml_status: str,
    investor_class: str,
    jurisdiction_code: str,
    expiry_round: int,
    transfer_locked: bool,
    receive_locked: bool,
    auditor_authorized: bool,
    lock_until_round: int = 0,
    travel_rule_attested: bool = False,
    sanctions_cleared: bool = False,
    sanctions_screening_cid: str = "",
    ubo_parent_entity: str = "",
    ownership_pct: int = 0,
) -> str:
    return _join(
        [
            "syncHolderCompliance",
            _string_arg(token_id),
            _address_arg(holder),
            _string_arg(kyc_status),
            _string_arg(aml_status),
            _string_arg(investor_class),
            _string_arg(jurisdiction_code),
            _big_int_arg(expiry_round),
            _bool_arg(transfer_locked),
            _bool_arg(receive_locked),
            _bool_arg(auditor_authorized),
            _big_int_arg(lock_until_round),
            _bool_arg(travel_rule_attested),
            _bool_arg(sanctions_cleared),
            _string_arg(sanctions_screening_cid),
            _string_arg(ubo_parent_entity),
            _big_int_arg(ownership_pct),
        ]
    )


def build_register_identity_data(
    subject: Address,
    legal_name: str,
    jurisdiction_code: str,
    registration_number: str,
    entity_type: str,
) -> str:
    return _join(
        [
            "registerIdentity",
            _address_arg(subject),
            _string_arg(legal_name),
            _string_arg(jurisdiction_code),
            _string_arg(registration_number),
            _string_arg(entity_type),
        ]
    )


def build_register_identity_commitment_data(
    subject: Address,
    identity_ref_hash: bytes,
    jurisdiction_code: str,
    entity_type: str,
) -> str:
    return _join(
        [
            "registerIdentityCommitment",
            _address_arg(subject),
            _bytes32_arg(identity_ref_hash, "identity_ref_hash"),
            _string_arg(jurisdiction_code),
            _string_arg(entity_type),
        ]
    )


def build_update_compliance_status_data(
    subject: Address,
    kyc_status: str,
    aml_status: str,
    investor_class: str,
    expiry_round: int,
) -> str:
    return _join(
        [
            "updateComplianceStatus",
            _address_arg(subject),
            _string_arg(kyc_status),
            _string_arg(aml_status),
            _string_arg(investor_class),
            _big_int_arg(expiry_round),
        ]
    )


def build_record_attestation_data(
    token_id: str,
    subject: Address,
    attestation_type: str,
    evidence_hash: str,
    approved: bool,
) -> str:
    return _join(
        [
            "recordAttestation",
            _string_arg(token_id),
            _address_arg(subject),
            _string_arg(attestation_type),
            _string_arg(evidence_hash),
            _bool_arg(approved),
        ]
    )


def build_revoke_attestation_data(token_id: str, subject: Address) -> str:
    return _join(["revokeAttestation", _string_arg(token_id), _address_arg(subject)])


def build_set_auditor_data(auditor: Address) -> str:
    return _join(["setAuditor", _address_arg(auditor)])


def build_accept_auditor_data() -> str:
    return _join(["acceptAuditor"])


def build_revoke_auditor_data() -> str:
    return _join(["revokeAuditor"])


def build_initiate_wind_down_data(token_id: str) -> str:
    return _join(["initiateWindDown", _string_arg(token_id)])


def build_attach_asset_legal_custody_pack_data(
    token_id: str,
    legal_pack_hash: bytes,
    custody_attestation_hash: bytes,
    insurance_ref_hash: bytes,
    valuation_authority: Address,
    redemption_terms_hash: bytes,
    asset_state_proof_hash: bytes,
) -> str:
    return _join(
        [
            "attachAssetLegalCustodyPack",
            _string_arg(token_id),
            _bytes32_arg(legal_pack_hash, "legal_pack_hash"),
            _bytes32_arg(custody_attestation_hash, "custody_attestation_hash"),
            _bytes32_arg(insurance_ref_hash, "insurance_ref_hash"),
            _address_arg(valuation_authority),
            _bytes32_arg(redemption_terms_hash, "redemption_terms_hash"),
            _bytes32_arg(asset_state_proof_hash, "asset_state_proof_hash"),
        ]
    )


# ── M-01 / ChatGPT-AUD-005: MiCA policy-registry builders ──────────


def build_deactivate_token_policy_data(token_id: str) -> str:
    return _join(["deactivateTokenPolicy", _string_arg(token_id)])


def build_set_white_paper_cid_data(token_id: str, cid: str) -> str:
    return _join(["setWhitePaperCid", _string_arg(token_id), _string_arg(cid)])


def build_set_registration_status_data(token_id: str, status: str) -> str:
    return _join(["setRegistrationStatus", _string_arg(token_id), _string_arg(status)])


# ── M-01: asset-manager lifecycle builders ─────────────────────────


def build_update_asset_data(
    token_id: str,
    carrier_type: str,
    asset_class: str,
) -> str:
    return _join(
        [
            "updateAsset",
            _string_arg(token_id),
            _string_arg(carrier_type),
            _string_arg(asset_class),
        ]
    )


# ── M-01: identity-registry GDPR + config builders ─────────────────


def build_deactivate_identity_data(subject: Address) -> str:
    return _join(["deactivateIdentity", _address_arg(subject)])


def build_erase_identity_data(subject: Address) -> str:
    return _join(["eraseIdentity", _address_arg(subject)])


def build_set_validity_config_data(default_rounds: int, max_rounds: int) -> str:
    return _join(
        [
            "setValidityConfig",
            _big_int_arg(default_rounds),
            _big_int_arg(max_rounds),
        ]
    )


# ── M-01: governance-module propose / accept / revoke ──────────────
#
# These three builders serve asset-manager, identity-registry, and
# policy-registry because all three inherit `DrwaGovernanceModule`
# with an identical ABI shape.


def build_set_governance_data(governance: Address) -> str:
    return _join(["setGovernance", _address_arg(governance)])


def build_accept_governance_data() -> str:
    return _join(["acceptGovernance"])


def build_revoke_governance_data() -> str:
    return _join(["revokeGovernance"])


# ── M-01: drwa-auth-admin multisig workflow builders ───────────────


def build_propose_update_caller_address_data(domain: str, new_address: str) -> str:
    return _join(
        [
            "proposeUpdateCallerAddress",
            _string_arg(domain),
            _string_arg(new_address),
        ]
    )


def build_propose_add_signer_data(new_signer: Address) -> str:
    return _join(["proposeAddSigner", _address_arg(new_signer)])


def build_propose_remove_signer_data(signer: Address) -> str:
    return _join(["proposeRemoveSigner", _address_arg(signer)])


def build_propose_replace_signer_data(old_signer: Address, new_signer: Address) -> str:
    return _join(
        [
            "proposeReplaceSigner",
            _address_arg(old_signer),
            _address_arg(new_signer),
        ]
    )


def build_propose_change_quorum_data(new_quorum: int) -> str:
    # ABI u32; _big_int_arg handles any positive integer encoding.
    return _join(["proposeChangeQuorum", _big_int_arg(new_quorum)])


def build_sign_data(action_id: int) -> str:
    return _join(["sign", _big_int_arg(action_id)])


def build_unsign_data(action_id: int) -> str:
    return _join(["unsign", _big_int_arg(action_id)])


def build_discard_action_data(action_id: int) -> str:
    return _join(["discardAction", _big_int_arg(action_id)])


def build_perform_action_data(action_id: int) -> str:
    return _join(["performAction", _big_int_arg(action_id)])
