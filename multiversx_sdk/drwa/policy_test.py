from multiversx_sdk.drwa import get_drwa_policy_summary, is_drwa_token


def test_get_drwa_policy_summary():
    summary = get_drwa_policy_summary(
        {
            "drwa": {
                "regulated": True,
                "tokenPolicyVersion": 4,
                "globalPause": False,
                "strictAuditorMode": True,
                "travel_rule_required": True,
                "sanctions_screening_enabled": False,
            }
        }
    )

    assert summary is not None
    assert summary.regulated is True
    assert summary.token_policy_version == 4
    assert summary.strict_auditor_mode is True
    assert summary.travel_rule_required is True
    assert summary.sanctions_screening_enabled is False
    assert is_drwa_token({"drwa": {"regulated": True}}) is True
