import pytest
import requests
import os
from dotenv import load_dotenv
from supabase import create_client, Client
 
load_dotenv()
 
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
AI_BASE_URL  = "http://localhost:5000"
 
 
class TestResaaIntegration:
 
    # ---------------------------------------------------------
    # Test Case 1: Supabase Database Connection
    # ---------------------------------------------------------
    def test_supabase_connection(self):
        """
        Integration Test 1: Verify system can connect to Supabase database.
        """
        # 1. Input: Load credentials from environment
        url: str = os.environ.get("SUPABASE_URL")
        key: str = os.environ.get("SUPABASE_KEY")
 
        # Check if credentials exist before running
        if not url or not key:
            pytest.skip("Supabase credentials missing in .env")
 
        try:
            # 2. Act: Initialize client and attempt a simple query
            supabase: Client = create_client(url, key)
 
            # Select 1 record just to verify connection is alive
            response = supabase.table("auction").select("*").limit(1).execute()
 
            # 3. Assert: Verify the connection was successful
            # If the query runs without error, the connection is good.
            assert response.data is not None, "Failed to retrieve data from Supabase"
            assert isinstance(response.data, list), "Data format is incorrect"
 
            print("\nTest 1 Passed: Connected to Supabase successfully.")
            print(f"Records returned: {len(response.data)}")
 
        except Exception as e:
            print(f"\nTest 1 Failed: Could not connect to Supabase")
            raise

     # ---------------------------------------------------------
    # Test Case 2 : AI Property Analysis API
    # ---------------------------------------------------------
    def test_ai_price_prediction(self):

        property_input = {
            "area_sqm":       300,
            "neighborhood":   "الروضة",
            "property_type":  "أرض",
            "classification": "سكني",
            "plan_no":        "0",
            "parcel_no":      "0",
        }
        try:
            # 2. Act: Send request to the real AI prediction API
            response = requests.post(
                f"{AI_BASE_URL}/predict",
                json=property_input,
                timeout=10
            )
 
            # 3. Assert: Response is successful and has required fields
            assert response.status_code == 200, \
                f"Expected status 200, got {response.status_code}"
 
            data = response.json()
 
            assert "total_price"      in data, "Missing field: total_price"
            assert "price_range"      in data, "Missing field: price_range"
            assert "demand_indicator" in data, "Missing field: demand_indicator"
            assert data["total_price"] > 0,    "total_price must be greater than zero"
            assert data["price_range"]["high"] > data["price_range"]["low"], \
                "price_range high must be greater than low"
 
            print("\nTest 3 Passed: AI API returned valid prediction.")
        except AssertionError as e:
            print(f"\nTest 3 Failed: {e}")
            raise
 

 