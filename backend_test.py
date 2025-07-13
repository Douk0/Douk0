#!/usr/bin/env python3
"""
Backend API Test Suite for CVC (HVAC) Application
Tests all API endpoints and validates HVAC calculations
"""

import requests
import sys
import json
from datetime import datetime
from typing import Dict, Any

class CVCAPITester:
    def __init__(self, base_url="https://fad2cbbb-fff3-4000-8dfa-9e1d7658351d.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.created_building_id = None

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED {details}")
        else:
            print(f"❌ {name} - FAILED {details}")

    def test_api_root(self) -> bool:
        """Test GET /api/ endpoint"""
        try:
            response = requests.get(f"{self.api_url}/", timeout=30)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                expected_message = "API CVC - Logiciel d'étude des bâtiments"
                if data.get("message") == expected_message:
                    self.log_test("API Root", True, f"- Status: {response.status_code}, Message: {data.get('message')}")
                else:
                    self.log_test("API Root", False, f"- Unexpected message: {data.get('message')}")
                    success = False
            else:
                self.log_test("API Root", False, f"- Status: {response.status_code}")
            
            return success
        except Exception as e:
            self.log_test("API Root", False, f"- Error: {str(e)}")
            return False

    def test_create_building(self) -> str:
        """Test POST /api/buildings endpoint with test building data"""
        test_building = {
            "name": "Test Bureau Paris",
            "surface": 100.0,
            "volume": 270.0,
            "occupancy": 12,
            "climate_zone": "paris",
            "insulation_level": "moyenne",
            "building_type": "bureau",
            "orientation": "sud",
            "window_area": 15.0,
            "ceiling_height": 2.7
        }
        
        try:
            response = requests.post(
                f"{self.api_url}/buildings",
                json=test_building,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            success = response.status_code == 200
            
            if success:
                data = response.json()
                building_id = data.get('id')
                if building_id:
                    self.created_building_id = building_id
                    self.log_test("Create Building", True, f"- Building ID: {building_id}")
                    
                    # Validate returned data
                    for key, expected_value in test_building.items():
                        if data.get(key) != expected_value:
                            self.log_test("Create Building Data Validation", False, 
                                        f"- {key}: expected {expected_value}, got {data.get(key)}")
                            return None
                    
                    self.log_test("Create Building Data Validation", True, "- All fields match")
                    return building_id
                else:
                    self.log_test("Create Building", False, "- No building ID returned")
            else:
                self.log_test("Create Building", False, f"- Status: {response.status_code}, Response: {response.text}")
            
            return None
        except Exception as e:
            self.log_test("Create Building", False, f"- Error: {str(e)}")
            return None

    def test_get_buildings(self) -> bool:
        """Test GET /api/buildings endpoint"""
        try:
            response = requests.get(f"{self.api_url}/buildings", timeout=30)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if isinstance(data, list):
                    building_count = len(data)
                    self.log_test("Get Buildings", True, f"- Found {building_count} buildings")
                    
                    # If we created a building, verify it's in the list
                    if self.created_building_id:
                        found_building = any(b.get('id') == self.created_building_id for b in data)
                        if found_building:
                            self.log_test("Get Buildings - Find Created", True, f"- Created building found in list")
                        else:
                            self.log_test("Get Buildings - Find Created", False, f"- Created building not found in list")
                            return False
                else:
                    self.log_test("Get Buildings", False, "- Response is not a list")
                    return False
            else:
                self.log_test("Get Buildings", False, f"- Status: {response.status_code}")
            
            return success
        except Exception as e:
            self.log_test("Get Buildings", False, f"- Error: {str(e)}")
            return False

    def test_get_single_building(self, building_id: str) -> bool:
        """Test GET /api/buildings/{building_id} endpoint"""
        if not building_id:
            self.log_test("Get Single Building", False, "- No building ID provided")
            return False
            
        try:
            response = requests.get(f"{self.api_url}/buildings/{building_id}", timeout=30)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if data.get('id') == building_id:
                    self.log_test("Get Single Building", True, f"- Building retrieved: {data.get('name')}")
                else:
                    self.log_test("Get Single Building", False, f"- ID mismatch: expected {building_id}, got {data.get('id')}")
                    return False
            else:
                self.log_test("Get Single Building", False, f"- Status: {response.status_code}")
            
            return success
        except Exception as e:
            self.log_test("Get Single Building", False, f"- Error: {str(e)}")
            return False

    def test_calculate_hvac(self, building_id: str) -> Dict[str, Any]:
        """Test POST /api/calculate/{building_id} endpoint"""
        if not building_id:
            self.log_test("Calculate HVAC", False, "- No building ID provided")
            return None
            
        try:
            response = requests.post(f"{self.api_url}/calculate/{building_id}", timeout=45)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                
                # Validate required fields
                required_fields = [
                    'building_id', 'heating_load', 'cooling_load', 'heating_power',
                    'cooling_power', 'ventilation_flow', 'energy_consumption',
                    'equipment_recommendations'
                ]
                
                missing_fields = [field for field in required_fields if field not in data]
                if missing_fields:
                    self.log_test("Calculate HVAC", False, f"- Missing fields: {missing_fields}")
                    return None
                
                # Validate calculation results are reasonable for test building
                heating_power = data.get('heating_power', 0)
                cooling_power = data.get('cooling_power', 0)
                ventilation_flow = data.get('ventilation_flow', 0)
                energy_consumption = data.get('energy_consumption', 0)
                
                # Basic sanity checks for a 100m² office in Paris
                if not (5 <= heating_power <= 25):
                    self.log_test("Calculate HVAC - Heating Power", False, 
                                f"- Heating power {heating_power} kW seems unrealistic for 100m² office")
                else:
                    self.log_test("Calculate HVAC - Heating Power", True, f"- {heating_power:.1f} kW")
                
                if not (3 <= cooling_power <= 20):
                    self.log_test("Calculate HVAC - Cooling Power", False,
                                f"- Cooling power {cooling_power} kW seems unrealistic for 100m² office")
                else:
                    self.log_test("Calculate HVAC - Cooling Power", True, f"- {cooling_power:.1f} kW")
                
                if not (200 <= ventilation_flow <= 1000):
                    self.log_test("Calculate HVAC - Ventilation", False,
                                f"- Ventilation flow {ventilation_flow} m³/h seems unrealistic")
                else:
                    self.log_test("Calculate HVAC - Ventilation", True, f"- {ventilation_flow:.0f} m³/h")
                
                if not (1000 <= energy_consumption <= 15000):
                    self.log_test("Calculate HVAC - Energy Consumption", False,
                                f"- Energy consumption {energy_consumption} kWh/an seems unrealistic")
                else:
                    self.log_test("Calculate HVAC - Energy Consumption", True, f"- {energy_consumption:.0f} kWh/an")
                
                # Check equipment recommendations
                recommendations = data.get('equipment_recommendations', [])
                if len(recommendations) >= 3:
                    self.log_test("Calculate HVAC - Recommendations", True, f"- {len(recommendations)} recommendations")
                else:
                    self.log_test("Calculate HVAC - Recommendations", False, f"- Only {len(recommendations)} recommendations")
                
                self.log_test("Calculate HVAC", True, f"- All calculations completed")
                return data
            else:
                self.log_test("Calculate HVAC", False, f"- Status: {response.status_code}, Response: {response.text}")
            
            return None
        except Exception as e:
            self.log_test("Calculate HVAC", False, f"- Error: {str(e)}")
            return None

    def test_get_hvac_results(self, building_id: str) -> bool:
        """Test GET /api/results/{building_id} endpoint"""
        if not building_id:
            self.log_test("Get HVAC Results", False, "- No building ID provided")
            return False
            
        try:
            response = requests.get(f"{self.api_url}/results/{building_id}", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if isinstance(data, list):
                    results_count = len(data)
                    self.log_test("Get HVAC Results", True, f"- Found {results_count} results")
                    
                    if results_count > 0:
                        # Validate the latest result
                        latest_result = data[0]  # Assuming sorted by timestamp
                        if latest_result.get('building_id') == building_id:
                            self.log_test("Get HVAC Results - Validation", True, "- Result belongs to correct building")
                        else:
                            self.log_test("Get HVAC Results - Validation", False, "- Result building ID mismatch")
                            return False
                else:
                    self.log_test("Get HVAC Results", False, "- Response is not a list")
                    return False
            else:
                self.log_test("Get HVAC Results", False, f"- Status: {response.status_code}")
            
            return success
        except Exception as e:
            self.log_test("Get HVAC Results", False, f"- Error: {str(e)}")
            return False

    def run_full_test_suite(self):
        """Run complete test suite"""
        print("🚀 Starting CVC API Test Suite")
        print(f"📍 Testing API at: {self.api_url}")
        print("=" * 60)
        
        # Test 1: API Root
        if not self.test_api_root():
            print("❌ API Root test failed - stopping tests")
            return False
        
        # Test 2: Create Building
        building_id = self.test_create_building()
        if not building_id:
            print("❌ Create Building test failed - stopping tests")
            return False
        
        # Test 3: Get Buildings List
        if not self.test_get_buildings():
            print("❌ Get Buildings test failed")
        
        # Test 4: Get Single Building
        if not self.test_get_single_building(building_id):
            print("❌ Get Single Building test failed")
        
        # Test 5: Calculate HVAC
        hvac_results = self.test_calculate_hvac(building_id)
        if not hvac_results:
            print("❌ Calculate HVAC test failed")
            return False
        
        # Test 6: Get HVAC Results
        if not self.test_get_hvac_results(building_id):
            print("❌ Get HVAC Results test failed")
        
        return True

    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print(f"Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Tests Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if self.tests_passed == self.tests_run:
            print("🎉 ALL TESTS PASSED!")
            return True
        else:
            print("⚠️  SOME TESTS FAILED")
            return False

def main():
    """Main test execution"""
    print("CVC (HVAC) Backend API Test Suite")
    print("Testing comprehensive building calculation system")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tester = CVCAPITester()
    
    try:
        success = tester.run_full_test_suite()
        final_result = tester.print_summary()
        
        return 0 if final_result else 1
        
    except KeyboardInterrupt:
        print("\n⏹️  Tests interrupted by user")
        return 1
    except Exception as e:
        print(f"\n💥 Unexpected error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())