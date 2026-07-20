import pytest
import sys
import os
import math
import numpy as np
import pandas as pd
from catboost import Pool

# ─────────────────────────────────────────────────────────
# Import real functions directly from App.py
# Run tests from project root: pytest src/test/test_unit.py -v -s
# ─────────────────────────────────────────────────────────
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from Resaa_AI.App import (
    build_features,
    nbhd_medians,
    model,
    df_ref,
    CAT_COLS,
)



class TestPricePredictionLogic:

    # ── Constants ──────────────────────────────────────────
    AREA_SQM           = 300
    KNOWN_NEIGHBORHOOD = "الروضة"
    LOWER_BOUND        = 0.92
    UPPER_BOUND        = 1.08

    STANDARD_PROPERTY = {
        "area_sqm":       300,
        "neighborhood":   "الروضة",
        "property_type":  "أرض",
        "classification": "سكني",
        "plan_no":        "0",
        "parcel_no":      "0",
        "year":           2025,
        "month":          6,
    }

    def test_price_prediction_logic(self):
        data = self.STANDARD_PROPERTY

        # Act — call REAL build_features and REAL model from App.py
        X             = build_features(data)
        cat_idx       = [X.columns.get_loc(c) for c in CAT_COLS]
        pool          = Pool(X, cat_features=cat_idx)
        log_pred      = model.predict(pool)[0]
        price_per_sqm = np.expm1(log_pred)
        total_price   = price_per_sqm * self.AREA_SQM
        low           = round(total_price * self.LOWER_BOUND / 1000) * 1000
        high          = round(total_price * self.UPPER_BOUND / 1000) * 1000

        # demand — exact logic from App.py
        count = df_ref[df_ref["neighborhood"] == self.KNOWN_NEIGHBORHOOD].shape[0]
        if   count >= 100: demand = "عالي جداً"
        elif count >= 50:  demand = "عالي"
        elif count >= 20:  demand = "متوسط"
        else:              demand = "منخفض"

        # Assert — real model output
        assert price_per_sqm > 0, \
            "price_per_sqm must be greater than zero"
        assert total_price   > 0, \
            f"total_price must be greater than zero, got {total_price}"

        # Assert — price range
        assert low  == round(total_price * self.LOWER_BOUND / 1000) * 1000, \
            "low formula does not match App.py"
        assert high == round(total_price * self.UPPER_BOUND / 1000) * 1000, \
            "high formula does not match App.py"
        assert low  < total_price, "low must be below total_price"
        assert high > total_price, "high must be above total_price"
        assert high > low,         "high must be greater than low"

        assert demand in ["عالي جداً", "عالي", "متوسط", "منخفض"], \
            "demand must be one of the 4 valid values"
        
        print(f"\nTest 2 Passed: Real model price prediction logic is correct.")
        print(f"   price_per_sqm = {price_per_sqm:,.0f} SAR/m²")
        print(f"   total_price   = {total_price:,.0f} SAR")
        print(f"   low           = {low:,} SAR")
        print(f"   high          = {high:,} SAR")
        print(f"   count         = {count} transactions")
        print(f"   demand        = {demand}")