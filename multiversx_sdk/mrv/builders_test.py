from multiversx_sdk.core import Address
from multiversx_sdk.mrv.builders import (
    build_anchor_gsoc_reserve_proof_data,
    build_anchor_report_v2_data,
    build_anchor_reserve_proof_data,
    build_burn_and_retire_gsoc_data,
    build_cancel_reservation_data,
    build_confirm_retirement_burn_data,
    build_create_issuance_lot_data,
    build_create_verification_case_data,
    build_initiate_retirement_data,
    build_record_issuance_lot_reversal_data,
    build_record_serial_retirement_data,
    build_register_gsoc_bundle_data,
    build_register_methodology_data,
    build_register_project_data,
    build_register_serial_batch_data,
    build_reserve_serial_data,
    build_retire_issuance_lot_data,
    decode_mrv_report_anchored_v2_event,
)


def test_build_register_methodology_data():
    data = build_register_methodology_data("meth-1", "v1.0", "sha256:pack", "draft", 10, 0)

    assert data == "registerMethodology@6d6574682d31@76312e30@7368613235363a7061636b@6472616674@0a@00"


def test_build_register_project_data():
    data = build_register_project_data("project-1", "tenant-1", "asset-1", "2026-Q1", "meth-1", "v1", "registered")

    assert (
        data
        == "registerProject@70726f6a6563742d31@74656e616e742d31@61737365742d31"
        "@323032362d5131@6d6574682d31@7631@72656769737465726564"
    )


def test_build_verification_and_issuance_lifecycle_data():
    assignee = Address.new_from_hex("06" * 32)
    verification = build_create_verification_case_data("case-1", "project", "project-1", assignee, 11)

    assert (
        verification
        == "createVerificationCase@636173652d31@70726f6a656374@70726f6a6563742d31@"
        + ("06" * 32)
        + "@0b"
    )

    issuance = build_create_issuance_lot_data("lot-1", "project-1", "case-1", 2026, 1234500, "")
    assert issuance.startswith("createIssuanceLot@6c6f742d31")
    assert build_retire_issuance_lot_data("lot-1") == "retireIssuanceLot@6c6f742d31"


def test_build_adjacent_carbon_gsoc_and_reserve_proof_data():
    beneficiary = Address.new_from_hex("06" * 32)

    assert (
        build_initiate_retirement_data("ret-1", "lot-1", "project-1", 1000, beneficiary)
        == "initiateRetirement@7265742d31@6c6f742d31@70726f6a6563742d31@03e8@" + ("06" * 32)
    )
    assert build_confirm_retirement_burn_data("ret-1", "txhash") == "confirmRetirementBurn@7265742d31@747868617368"
    assert (
        build_record_issuance_lot_reversal_data("lot-1", 50, "lot-2")
        == "recordIssuanceLotReversal@6c6f742d31@32@6c6f742d32"
    )
    assert (
        build_register_gsoc_bundle_data("PAI-1", 2, "b" * 32)
        == "registerGsocBundle@5041492d31@02@" + ("62" * 32)
    )
    assert (
        build_burn_and_retire_gsoc_data("ITMO-1", 25, "Beneficiary", beneficiary)
        == "burnAndRetireGsoc@49544d4f2d31@19@42656e6566696369617279@" + ("06" * 32)
    )
    assert build_reserve_serial_data("ITMO-1") == "reserveSerial@49544d4f2d31"
    assert (
        build_register_serial_batch_data("ITMO-1", "project-1", 2026, "0001", "0100", 100)
        == "registerSerialBatch@49544d4f2d31@70726f6a6563742d31@07ea@30303031@30313030@64"
    )
    assert build_cancel_reservation_data("ITMO-1") == "cancelReservation@49544d4f2d31"
    assert (
        build_record_serial_retirement_data("ITMO-1", "Beneficiary", beneficiary, "burn-tx")
        == "recordRetirement@49544d4f2d31@42656e6566696369617279@" + ("06" * 32) + "@6275726e2d7478"
    )
    assert (
        build_anchor_reserve_proof_data("DVCU-123", 1000, 100, 200, "m" * 32, 55)
        == "anchorReserveProof@445643552d313233@03e8@64@c8@" + ("6d" * 32) + "@37"
    )
    assert (
        build_anchor_gsoc_reserve_proof_data("project-1", 100, 10, 2, "h" * 32, 56)
        == "anchorGsocReserveProof@70726f6a6563742d31@64@0a@02@" + ("68" * 32) + "@38"
    )


def test_build_anchor_report_v2_data():
    data = build_anchor_report_v2_data(
        "report-1",
        "tenant-1",
        "farm-1",
        "season-1",
        "project-1",
        "sha256:report",
        "sha256",
        "json-canonical",
        3,
        1729818000,
        "sha256:manifest",
    )

    assert (
        data
        == "anchorReportV2@7265706f72742d31@74656e616e742d31@6661726d2d31@736561736f6e2d31"
        "@70726f6a6563742d31@7368613235363a7265706f7274@736861323536@6a736f6e2d63616e6f6e6963616c"
        "@03@671aed90@7368613235363a6d616e6966657374"
    )


def test_decode_mrv_report_anchored_v2_event():
    event = decode_mrv_report_anchored_v2_event(
        ["7265706f72742d31", "74656e616e742d31", "6661726d2d31", "736561736f6e2d31"],
        [
            "7368613235363a7265706f7274",
            "736861323536",
            "6a736f6e2d63616e6f6e6963616c",
            "03",
            "671aed90",
            "70726f6a6563742d31",
            "7368613235363a6d616e6966657374",
        ],
    )

    assert event.report_id == "report-1"
    assert event.methodology_version == 3
    assert event.anchored_at == 1729818000
    assert event.public_project_id == "project-1"
