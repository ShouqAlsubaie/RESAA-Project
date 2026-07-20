import pytest
import sys
import os
import math
import numpy as np
import pandas as pd

# ─────────────────────────────────────────────────────────
# Run tests from project root:
# pytest src/test/test_starting_price_and_auction_time.py -v -s
# ─────────────────────────────────────────────────────────
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


# =========================================================
# Unit Test — Starting Price & Best Auction Time Logic
# Objective: Verify the feature-engineering logic used by
# Model B for auction starting price strategy and timing.
# =========================================================
class TestStartingPriceAndAuctionTime:

    # ── Constants ──────────────────────────────────────────
    START_PRICE = 1_000_000
    HIGHEST_BID = 1_250_000
    AREA = 500
    DURATION_HOURS = 48
    START_HOUR = 19
    START_MONTH = 6
    START_DAYOFWEEK = 4  # Friday in pandas: Monday=0 ... Friday=4
    START_QUARTER = 2
    START_TIME = pd.Timestamp("2025-06-06 19:30:00")

    # Historical ratios similar to auction_model_meta.json logic
    GLOBAL_RATIO = 1.10
    TIME_PERIOD_MAP = {
        "morning": 1.05,
        "afternoon": 1.08,
        "evening": 1.25,
        "night": 1.02,
    }
    DAY_GROUP_MAP = {
        "weekday": 1.07,
        "weekend": 1.18,
    }
    MONTH_PART_MAP = {
        "beginning_month": 1.12,
        "middle_month": 1.06,
        "end_month": 1.09,
    }
    SEASON_MAP = {
        "Q1": 1.05,
        "Q2": 1.15,
        "Q3": 1.08,
        "Q4": 1.10,
    }

    # ── Helper functions copied from Model B training logic ──
    def map_time_period(self, hour):
        if 6 <= hour <= 11:
            return "morning"
        elif 12 <= hour <= 16:
            return "afternoon"
        elif 17 <= hour <= 21:
            return "evening"
        else:
            return "night"

    def month_part(self, dt):
        if dt.day <= 10:
            return "beginning_month"
        elif dt.day <= 20:
            return "middle_month"
        else:
            return "end_month"

    def build_auction_features(self, data):
        """
        Builds the important auction features used by Model B.
        This does not train the model. It only tests the logic that prepares
        auction inputs before prediction.
        """
        row = data.copy()

        row["time_period"] = self.map_time_period(row["start_hour"])
        row["day_group"] = "weekend" if row["start_dayofweek"] in [4, 5] else "weekday"
        row["month_part"] = self.month_part(row["start_time"])
        row["season_group"] = f"Q{int(row['start_quarter'])}"

        row["is_weekend"] = 1 if row["start_dayofweek"] in [4, 5] else 0
        row["is_morning"] = 1 if 6 <= row["start_hour"] <= 11 else 0
        row["is_evening"] = 1 if 17 <= row["start_hour"] <= 21 else 0

        row["start_price_log"] = np.log1p(row["start_price"])
        row["area_log"] = np.log1p(row["area"])
        row["duration_log"] = np.log1p(row["duration_hours"])
        row["start_price_per_sqm"] = row["start_price"] / (row["area"] + 1)
        row["area_x_price"] = row["area"] * row["start_price"]

        row["hour_sin"] = np.sin(2 * np.pi * row["start_hour"] / 24)
        row["hour_cos"] = np.cos(2 * np.pi * row["start_hour"] / 24)
        row["month_sin"] = np.sin(2 * np.pi * row["start_month"] / 12)
        row["month_cos"] = np.cos(2 * np.pi * row["start_month"] / 12)

        row["time_period_ratio_hist"] = self.TIME_PERIOD_MAP.get(row["time_period"], self.GLOBAL_RATIO)
        row["day_group_ratio_hist"] = self.DAY_GROUP_MAP.get(row["day_group"], self.GLOBAL_RATIO)
        row["month_part_ratio_hist"] = self.MONTH_PART_MAP.get(row["month_part"], self.GLOBAL_RATIO)
        row["season_ratio_hist"] = self.SEASON_MAP.get(row["season_group"], self.GLOBAL_RATIO)

        return pd.DataFrame([row])

    def test_starting_price_and_auction_time_features(self):
        """
        Objective: Verify starting price feature engineering and auction timing logic.

        Test Criteria:
            Starting Price Features:
            - start_price = 1,000,000 SAR
            - area = 500 sqm
            - start_price_log must be log1p(1,000,000)
            - start_price_per_sqm must be 1,000,000 / (500 + 1)
            - area_x_price must be 500 * 1,000,000

            Auction Time Features:
            - hour = 19 -> evening
            - dayofweek = 4 -> weekend
            - date = 2025-06-06 -> beginning_month
            - quarter = 2 -> Q2
            - is_evening = 1, is_morning = 0, is_weekend = 1

            Historical Ratio Features:
            - evening ratio must be 1.25
            - weekend ratio must be 1.18
            - beginning_month ratio must be 1.12
            - Q2 season ratio must be 1.15
        """
        # Arrange
        data = {
            "start_price": self.START_PRICE,
            "highest_bid": self.HIGHEST_BID,
            "area": self.AREA,
            "duration_hours": self.DURATION_HOURS,
            "start_hour": self.START_HOUR,
            "start_month": self.START_MONTH,
            "start_dayofweek": self.START_DAYOFWEEK,
            "start_quarter": self.START_QUARTER,
            "start_time": self.START_TIME,
        }

        expected_start_price_log = np.log1p(self.START_PRICE)
        expected_area_log = np.log1p(self.AREA)
        expected_duration_log = np.log1p(self.DURATION_HOURS)
        expected_price_per_sqm = self.START_PRICE / (self.AREA + 1)
        expected_area_x_price = self.AREA * self.START_PRICE

        # Act
        result = self.build_auction_features(data)

        # Assert — required columns
        required_columns = [
            "time_period", "day_group", "month_part", "season_group",
            "is_weekend", "is_morning", "is_evening",
            "start_price_log", "area_log", "duration_log",
            "start_price_per_sqm", "area_x_price",
            "hour_sin", "hour_cos", "month_sin", "month_cos",
            "time_period_ratio_hist", "day_group_ratio_hist",
            "month_part_ratio_hist", "season_ratio_hist",
        ]
        for col in required_columns:
            assert col in result.columns, f"Missing column: {col}"

        # Assert — starting price calculations
        assert abs(result["start_price_log"].iloc[0] - expected_start_price_log) < 0.0001, \
            "start_price_log calculation is incorrect"
        assert abs(result["area_log"].iloc[0] - expected_area_log) < 0.0001, \
            "area_log calculation is incorrect"
        assert abs(result["duration_log"].iloc[0] - expected_duration_log) < 0.0001, \
            "duration_log calculation is incorrect"
        assert abs(result["start_price_per_sqm"].iloc[0] - expected_price_per_sqm) < 0.0001, \
            "start_price_per_sqm calculation is incorrect"
        assert result["area_x_price"].iloc[0] == expected_area_x_price, \
            "area_x_price calculation is incorrect"

        # Assert — auction timing logic
        assert result["time_period"].iloc[0] == "evening", "19:00 must be classified as evening"
        assert result["day_group"].iloc[0] == "weekend", "Friday/Saturday must be weekend"
        assert result["month_part"].iloc[0] == "beginning_month", "Day 6 must be beginning_month"
        assert result["season_group"].iloc[0] == "Q2", "June must be in Q2"
        assert result["is_weekend"].iloc[0] == 1, "is_weekend must be 1"
        assert result["is_evening"].iloc[0] == 1, "is_evening must be 1"
        assert result["is_morning"].iloc[0] == 0, "is_morning must be 0"

        # Assert — cyclic features must be within valid range
        assert -1 <= result["hour_sin"].iloc[0] <= 1, "hour_sin out of range"
        assert -1 <= result["hour_cos"].iloc[0] <= 1, "hour_cos out of range"
        assert -1 <= result["month_sin"].iloc[0] <= 1, "month_sin out of range"
        assert -1 <= result["month_cos"].iloc[0] <= 1, "month_cos out of range"

        # Assert — historical ratios
        assert result["time_period_ratio_hist"].iloc[0] == 1.25, "Evening ratio must be 1.25"
        assert result["day_group_ratio_hist"].iloc[0] == 1.18, "Weekend ratio must be 1.18"
        assert result["month_part_ratio_hist"].iloc[0] == 1.12, "Beginning month ratio must be 1.12"
        assert result["season_ratio_hist"].iloc[0] == 1.15, "Q2 ratio must be 1.15"

        print("\nTest Passed: Starting price and auction time features are correct.")
        print(f"   start_price_log      = {result['start_price_log'].iloc[0]:.4f}")
        print(f"   start_price_per_sqm  = {result['start_price_per_sqm'].iloc[0]:,.2f}")
        print(f"   area_x_price         = {result['area_x_price'].iloc[0]:,}")
        print(f"   time_period          = {result['time_period'].iloc[0]}")
        print(f"   day_group            = {result['day_group'].iloc[0]}")
        print(f"   month_part           = {result['month_part'].iloc[0]}")
        print(f"   season_group         = {result['season_group'].iloc[0]}")

    def test_best_auction_time_selection(self):
       
        # Arrange
        time_options = pd.DataFrame({
            "time_period": ["morning", "afternoon", "evening", "night"],
            "ratio_hist": [
                self.TIME_PERIOD_MAP["morning"],
                self.TIME_PERIOD_MAP["afternoon"],
                self.TIME_PERIOD_MAP["evening"],
                self.TIME_PERIOD_MAP["night"],
            ]
        })

        # Act
        best_time = time_options.sort_values("ratio_hist", ascending=False).iloc[0]
        expected_final_price = self.START_PRICE * best_time["ratio_hist"]

        # Assert
        assert best_time["time_period"] == "evening", "Best auction time must be evening"
        assert best_time["ratio_hist"] == 1.25, "Best time ratio must be 1.25"
        assert expected_final_price == 1_250_000, "Expected final price must be 1,250,000"

        print("\nTest Passed: Best auction time selection is correct.")
        print(f"   best_time            = {best_time['time_period']}")
        print(f"   best_ratio           = {best_time['ratio_hist']}")
        print(f"   expected_final_price = {expected_final_price:,.0f} SAR")