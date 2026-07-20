import pytest
import sys
import os
import json
import numpy as np
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from Resaa_AI.App import app, fraud_model, FRAUD_FEATURES, FRAUD_EXPLANATIONS

# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def call_detect_fraud(client, **feature_values) -> dict:
    
    payload  = {f: feature_values.get(f, 0) for f in FRAUD_FEATURES}
    response = client.post(
        "/detect-fraud",
        data=json.dumps(payload),
        content_type="application/json",
    )
    return response.get_json()


def mock_proba(value: float) -> np.ndarray:
    """Pin predict_proba to an exact probability for boundary tests."""
    return np.array([[1 - value, value]])


# ─────────────────────────────────────────────────────────────────────────────
# Bidder profiles used in real-model tests
# ─────────────────────────────────────────────────────────────────────────────

CLEAN_BIDDER = dict(
    total_auctions_participated       = 5,
    total_auctions_won                = 3,
    total_bids_history                = 10,
    historical_win_rate               = 0.60,
    bids_to_wins_ratio                = 3.3,
    starting_price                    = 200_000,
    final_price                       = 220_000,
    minimum_bid_increment             = 5_000,
    auction_duration_minutes          = 180,
    number_of_unique_bidders          = 12,
    total_bids_in_auction             = 8,
    bids_count_in_auction             = 2,
    bid_share_in_auction              = 0.15,
    avg_seconds_between_bids          = 400,
    first_bid_time_from_start_minutes = 90,
    last_bid_time_to_end_minutes      = 45,
    used_minimum_increment_ratio      = 0.30,
    bid_increment_avg                 = 5_000,
)

SHILL_BIDDER = dict(
    total_auctions_participated       = 200,
    total_auctions_won                = 5,
    total_bids_history                = 900,
    historical_win_rate               = 0.025,
    bids_to_wins_ratio                = 180,
    starting_price                    = 500_000,
    final_price                       = 520_000,
    minimum_bid_increment             = 1_000,
    auction_duration_minutes          = 30,
    number_of_unique_bidders          = 3,
    total_bids_in_auction             = 80,
    bids_count_in_auction             = 70,
    bid_share_in_auction              = 0.875,
    avg_seconds_between_bids          = 8,
    first_bid_time_from_start_minutes = 0.5,
    last_bid_time_to_end_minutes      = 0.2,
    used_minimum_increment_ratio      = 0.98,
    bid_increment_avg                 = 1_000,
)


# ─────────────────────────────────────────────────────────────────────────────
# Test class
# ─────────────────────────────────────────────────────────────────────────────

class TestFraudDetection:
    
    @pytest.fixture
    def client(self):
        """Flask test client — calls your real routes"""
        app.config["TESTING"] = True
        with app.test_client() as client:
            yield client

    # ── Real-model tests ──────────────────────────────────

    def test_shill_bidder_is_high_risk(self, client):
        """Shill bidder -> confidence ~97% -> fraud=True, HIGH."""
        result = call_detect_fraud(client, **SHILL_BIDDER)

        assert result["fraud"]      is True
        assert result["confidence"] >= 70.0
        assert result["risk_level"] == "HIGH"

        print(f"\nTest 3 — shill bidder: confidence={result['confidence']}%  risk={result['risk_level']}")


    def test_confidence_40_is_medium_risk(self, client):
        """40.0% -> fraud=True, MEDIUM (threshold is strict < 40)."""
        with patch.object(fraud_model, "predict_proba", return_value=mock_proba(0.400)):
            result = call_detect_fraud(client)

        assert result["fraud"]      is True
        assert result["confidence"] == 40.0
        assert result["risk_level"] == "MEDIUM"

        print(f"\nTest 6 — 40.0%: risk={result['risk_level']}")


    def test_confidence_70_is_high_risk(self, client):
        """70.0% -> fraud=True, HIGH (>= 70 boundary)."""
        with patch.object(fraud_model, "predict_proba", return_value=mock_proba(0.700)):
            result = call_detect_fraud(client)

        assert result["fraud"]      is True
        assert result["confidence"] == 70.0
        assert result["risk_level"] == "HIGH"

        print(f"\nTest 8 — 70.0%: risk={result['risk_level']}")

