from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from multiversx_sdk.core import Address
from multiversx_sdk.core.constants import ARGS_SEPARATOR


@dataclass(frozen=True)
class MrvReportAnchoredV2Event:
    report_id: str
    public_tenant_id: str
    public_farm_id: str
    public_season_id: str
    report_hash: str
    hash_algo: str
    canonicalization: str
    methodology_version: int
    anchored_at: int
    public_project_id: str
    evidence_manifest_hash: str


def _join(parts: Iterable[str]) -> str:
    return ARGS_SEPARATOR.join(parts)


def _string_arg(value: str) -> str:
    return value.encode("utf-8").hex()


def _uint_arg(value: int) -> str:
    if value < 0:
        raise ValueError("value must be non-negative")
    size = max(1, (value.bit_length() + 7) // 8)
    return value.to_bytes(size, "big").hex()


def _address_arg(value: Address) -> str:
    return value.to_hex()


def build_register_methodology_data(
    methodology_id: str,
    version_label: str,
    pack_digest: str,
    approval_status: str,
    effective_from: int,
    effective_to: int,
) -> str:
    return _join(
        [
            "registerMethodology",
            _string_arg(methodology_id),
            _string_arg(version_label),
            _string_arg(pack_digest),
            _string_arg(approval_status),
            _uint_arg(effective_from),
            _uint_arg(effective_to),
        ]
    )


def build_register_project_data(
    project_id: str,
    tenant_id: str,
    asset_id: str,
    reporting_period_id: str,
    methodology_id: str,
    methodology_version_label: str,
    status: str,
) -> str:
    return _join(
        [
            "registerProject",
            _string_arg(project_id),
            _string_arg(tenant_id),
            _string_arg(asset_id),
            _string_arg(reporting_period_id),
            _string_arg(methodology_id),
            _string_arg(methodology_version_label),
            _string_arg(status),
        ]
    )


def build_register_evidence_data(
    evidence_id: str,
    entity_type: str,
    entity_id: str,
    evidence_hash: str,
    manifest_hash: str,
    submitted_at: int,
) -> str:
    return _join(
        [
            "registerEvidence",
            _string_arg(evidence_id),
            _string_arg(entity_type),
            _string_arg(entity_id),
            _string_arg(evidence_hash),
            _string_arg(manifest_hash),
            _uint_arg(submitted_at),
        ]
    )


def build_create_verification_case_data(
    case_id: str,
    target_type: str,
    target_id: str,
    assignee: Address,
    updated_at: int,
) -> str:
    return _join(
        [
            "createVerificationCase",
            _string_arg(case_id),
            _string_arg(target_type),
            _string_arg(target_id),
            _address_arg(assignee),
            _uint_arg(updated_at),
        ]
    )


def build_update_verification_case_data(
    case_id: str,
    status: str,
    assignee: Address,
    verifier_statement_hash: str,
    verifier_attestation_ref: str,
    updated_at: int,
) -> str:
    return _join(
        [
            "updateVerificationCase",
            _string_arg(case_id),
            _string_arg(status),
            _address_arg(assignee),
            _string_arg(verifier_statement_hash),
            _string_arg(verifier_attestation_ref),
            _uint_arg(updated_at),
        ]
    )


def build_create_issuance_lot_data(
    lot_id: str,
    project_id: str,
    verification_case_id: str,
    vintage: int,
    quantity_scaled: int,
    replacement_for_lot_id: str,
) -> str:
    return _join(
        [
            "createIssuanceLot",
            _string_arg(lot_id),
            _string_arg(project_id),
            _string_arg(verification_case_id),
            _uint_arg(vintage),
            _uint_arg(quantity_scaled),
            _string_arg(replacement_for_lot_id),
        ]
    )


def build_retire_issuance_lot_data(lot_id: str) -> str:
    return _join(["retireIssuanceLot", _string_arg(lot_id)])


def build_reverse_issuance_lot_data(lot_id: str, reversed_amount_scaled: int, replacement_lot_id: str) -> str:
    return _join(["reverseIssuanceLot", _string_arg(lot_id), _uint_arg(reversed_amount_scaled), _string_arg(replacement_lot_id)])


def build_initiate_retirement_data(
    retirement_id: str,
    lot_id: str,
    project_id: str,
    amount_scaled: int,
    beneficiary: Address,
) -> str:
    return _join(
        [
            "initiateRetirement",
            _string_arg(retirement_id),
            _string_arg(lot_id),
            _string_arg(project_id),
            _uint_arg(amount_scaled),
            _address_arg(beneficiary),
        ]
    )


def build_confirm_retirement_burn_data(retirement_id: str, burn_tx_hash: str) -> str:
    return _join(["confirmRetirementBurn", _string_arg(retirement_id), _string_arg(burn_tx_hash)])


def build_record_issuance_lot_reversal_data(lot_id: str, reversed_amount_scaled: int, replacement_lot_id: str) -> str:
    return _join(
        [
            "recordIssuanceLotReversal",
            _string_arg(lot_id),
            _uint_arg(reversed_amount_scaled),
            _string_arg(replacement_lot_id),
        ]
    )


def build_register_gsoc_bundle_data(pai_id: str, monitoring_period_n: int, bundle_hash: str) -> str:
    return _join(["registerGsocBundle", _string_arg(pai_id), _uint_arg(monitoring_period_n), _string_arg(bundle_hash)])


def build_burn_and_retire_gsoc_data(
    itmo_serial: str,
    amount_scaled: int,
    beneficiary_name: str,
    beneficiary_address: Address,
) -> str:
    return _join(
        [
            "burnAndRetireGsoc",
            _string_arg(itmo_serial),
            _uint_arg(amount_scaled),
            _string_arg(beneficiary_name),
            _address_arg(beneficiary_address),
        ]
    )


def build_reserve_serial_data(itmo_serial: str) -> str:
    return _join(["reserveSerial", _string_arg(itmo_serial)])


def build_register_serial_batch_data(
    itmo_serial: str,
    project_id: str,
    vintage_year: int,
    serial_start: str,
    serial_end: str,
    quantity: int,
) -> str:
    return _join(
        [
            "registerSerialBatch",
            _string_arg(itmo_serial),
            _string_arg(project_id),
            _uint_arg(vintage_year),
            _string_arg(serial_start),
            _string_arg(serial_end),
            _uint_arg(quantity),
        ]
    )


def build_cancel_reservation_data(itmo_serial: str) -> str:
    return _join(["cancelReservation", _string_arg(itmo_serial)])


def build_record_serial_retirement_data(
    itmo_serial: str,
    beneficiary_name: str,
    beneficiary_address: Address,
    burn_tx_hash: str,
) -> str:
    return _join(
        [
            "recordRetirement",
            _string_arg(itmo_serial),
            _string_arg(beneficiary_name),
            _address_arg(beneficiary_address),
            _string_arg(burn_tx_hash),
        ]
    )


def build_anchor_reserve_proof_data(
    token_id: str,
    total_supply_scaled: int,
    total_buffer_scaled: int,
    total_retired_scaled: int,
    merkle_root: str,
    snapshot_block: int,
) -> str:
    return _join(
        [
            "anchorReserveProof",
            _string_arg(token_id),
            _uint_arg(total_supply_scaled),
            _uint_arg(total_buffer_scaled),
            _uint_arg(total_retired_scaled),
            _string_arg(merkle_root),
            _uint_arg(snapshot_block),
        ]
    )


def build_anchor_gsoc_reserve_proof_data(
    project_id: str,
    total_issued: int,
    total_retired: int,
    serial_count: int,
    itmo_serial_hash: str,
    snapshot_block: int,
) -> str:
    return _join(
        [
            "anchorGsocReserveProof",
            _string_arg(project_id),
            _uint_arg(total_issued),
            _uint_arg(total_retired),
            _uint_arg(serial_count),
            _string_arg(itmo_serial_hash),
            _uint_arg(snapshot_block),
        ]
    )


def build_anchor_report_v2_data(
    report_id: str,
    public_tenant_id: str,
    public_farm_id: str,
    public_season_id: str,
    public_project_id: str,
    report_hash: str,
    hash_algo: str,
    canonicalization: str,
    methodology_version: int,
    anchored_at: int,
    evidence_manifest_hash: str,
) -> str:
    return _join(
        [
            "anchorReportV2",
            _string_arg(report_id),
            _string_arg(public_tenant_id),
            _string_arg(public_farm_id),
            _string_arg(public_season_id),
            _string_arg(public_project_id),
            _string_arg(report_hash),
            _string_arg(hash_algo),
            _string_arg(canonicalization),
            _uint_arg(methodology_version),
            _uint_arg(anchored_at),
            _string_arg(evidence_manifest_hash),
        ]
    )


def build_amend_report_v2_data(
    report_id: str,
    public_tenant_id: str,
    public_farm_id: str,
    public_season_id: str,
    public_project_id: str,
    report_hash: str,
    hash_algo: str,
    canonicalization: str,
    methodology_version: int,
    anchored_at: int,
    evidence_manifest_hash: str,
) -> str:
    return build_anchor_report_v2_data(
        report_id,
        public_tenant_id,
        public_farm_id,
        public_season_id,
        public_project_id,
        report_hash,
        hash_algo,
        canonicalization,
        methodology_version,
        anchored_at,
        evidence_manifest_hash,
    ).replace("anchorReportV2", "amendReportV2", 1)


def decode_mrv_report_anchored_v2_event(topics: list[str], additional_data: list[str]) -> MrvReportAnchoredV2Event:
    return MrvReportAnchoredV2Event(
        report_id=_decode_text(_at(topics, 0)),
        public_tenant_id=_decode_text(_at(topics, 1)),
        public_farm_id=_decode_text(_at(topics, 2)),
        public_season_id=_decode_text(_at(topics, 3)),
        report_hash=_decode_text(_at(additional_data, 0)),
        hash_algo=_decode_text(_at(additional_data, 1)),
        canonicalization=_decode_text(_at(additional_data, 2)),
        methodology_version=_decode_uint(_at(additional_data, 3)),
        anchored_at=_decode_uint(_at(additional_data, 4)),
        public_project_id=_decode_text(_at(additional_data, 5)),
        evidence_manifest_hash=_decode_text(_at(additional_data, 6)),
    )


def _at(values: list[str], index: int) -> str:
    return values[index] if index < len(values) else ""


def _decode_text(value: str) -> str:
    if not value:
        return ""
    try:
        if len(value) % 2 == 0:
            return bytes.fromhex(value).decode("utf-8")
    except ValueError:
        return value
    return value


def _decode_uint(value: str) -> int:
    if not value:
        return 0
    try:
        return int(value, 16)
    except ValueError:
        return int(value, 10)
