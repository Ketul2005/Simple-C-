import requests
import sys
import json
from datetime import datetime

class DailyAffirmationAPITester:
    def __init__(self, base_url="https://2ad67f38-580a-4832-805b-9f7a2efc599c.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.created_entries = []  # Track created entries for cleanup

    def run_test(self, name, method, endpoint, expected_status, data=None, expected_keys=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                
                # Check response structure if expected_keys provided
                if expected_keys and response.content:
                    try:
                        response_data = response.json()
                        for key in expected_keys:
                            if key not in response_data:
                                print(f"⚠️  Warning: Expected key '{key}' not found in response")
                            else:
                                print(f"   ✓ Found expected key: {key}")
                    except json.JSONDecodeError:
                        print("   ⚠️  Warning: Response is not valid JSON")
                
                return True, response.json() if response.content else {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                if response.content:
                    try:
                        error_data = response.json()
                        print(f"   Error details: {error_data}")
                    except:
                        print(f"   Response text: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root endpoint"""
        return self.run_test(
            "Root Endpoint",
            "GET",
            "",
            200,
            expected_keys=["message"]
        )

    def test_get_all_affirmations(self):
        """Test getting all affirmations"""
        success, response = self.run_test(
            "Get All Affirmations",
            "GET",
            "api/affirmations",
            200,
            expected_keys=["affirmations"]
        )
        
        if success and "affirmations" in response:
            affirmations = response["affirmations"]
            print(f"   Found {len(affirmations)} affirmations")
            
            # Verify structure of first affirmation
            if affirmations and len(affirmations) > 0:
                first_affirmation = affirmations[0]
                required_fields = ["id", "text", "category"]
                for field in required_fields:
                    if field in first_affirmation:
                        print(f"   ✓ Affirmation has {field}")
                    else:
                        print(f"   ⚠️  Missing field: {field}")
        
        return success, response

    def test_get_specific_affirmation(self):
        """Test getting a specific affirmation"""
        return self.run_test(
            "Get Specific Affirmation (ID: 1)",
            "GET",
            "api/affirmations/1",
            200,
            expected_keys=["id", "text", "category"]
        )

    def test_get_nonexistent_affirmation(self):
        """Test getting a non-existent affirmation"""
        return self.run_test(
            "Get Non-existent Affirmation",
            "GET",
            "api/affirmations/999",
            404,
            expected_keys=["detail"]
        )

    def test_get_all_gratitude_entries(self):
        """Test getting all gratitude entries"""
        return self.run_test(
            "Get All Gratitude Entries",
            "GET",
            "api/gratitude",
            200
        )

    def test_create_gratitude_entry(self):
        """Test creating a gratitude entry"""
        test_entry = {
            "text": f"Test gratitude entry created at {datetime.now().isoformat()}",
            "date": datetime.now().isoformat()
        }
        
        success, response = self.run_test(
            "Create Gratitude Entry",
            "POST",
            "api/gratitude",
            200,
            data=test_entry,
            expected_keys=["id", "text", "date", "created_at"]
        )
        
        if success and "id" in response:
            entry_id = response["id"]
            self.created_entries.append(entry_id)
            print(f"   Created entry with ID: {entry_id}")
            return success, response
        
        return success, response

    def test_update_gratitude_entry(self, entry_id):
        """Test updating a gratitude entry"""
        updated_entry = {
            "text": f"Updated gratitude entry at {datetime.now().isoformat()}"
        }
        
        return self.run_test(
            "Update Gratitude Entry",
            "PUT",
            f"api/gratitude/{entry_id}",
            200,
            data=updated_entry,
            expected_keys=["id", "text", "date", "created_at"]
        )

    def test_delete_gratitude_entry(self, entry_id):
        """Test deleting a gratitude entry"""
        success, response = self.run_test(
            "Delete Gratitude Entry",
            "DELETE",
            f"api/gratitude/{entry_id}",
            200,
            expected_keys=["message"]
        )
        
        if success and entry_id in self.created_entries:
            self.created_entries.remove(entry_id)
        
        return success, response

    def test_update_nonexistent_entry(self):
        """Test updating a non-existent entry"""
        return self.run_test(
            "Update Non-existent Entry",
            "PUT",
            "api/gratitude/nonexistent-id",
            404,
            data={"text": "This should fail"},
            expected_keys=["detail"]
        )

    def test_delete_nonexistent_entry(self):
        """Test deleting a non-existent entry"""
        return self.run_test(
            "Delete Non-existent Entry",
            "DELETE",
            "api/gratitude/nonexistent-id",
            404,
            expected_keys=["detail"]
        )

    def test_create_invalid_entry(self):
        """Test creating an entry with invalid data"""
        return self.run_test(
            "Create Invalid Entry (Empty Text)",
            "POST",
            "api/gratitude",
            422,  # Validation error
            data={"text": ""}
        )

    def cleanup_created_entries(self):
        """Clean up any remaining test entries"""
        print(f"\n🧹 Cleaning up {len(self.created_entries)} test entries...")
        for entry_id in self.created_entries[:]:
            self.test_delete_gratitude_entry(entry_id)

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting Daily Affirmation & Gratitude Journal API Tests")
        print("=" * 60)

        # Test basic endpoints
        self.test_root_endpoint()
        
        # Test affirmations
        self.test_get_all_affirmations()
        self.test_get_specific_affirmation()
        self.test_get_nonexistent_affirmation()
        
        # Test gratitude entries - basic operations
        self.test_get_all_gratitude_entries()
        
        # Test CRUD operations
        success, create_response = self.test_create_gratitude_entry()
        
        if success and "id" in create_response:
            entry_id = create_response["id"]
            
            # Test update
            self.test_update_gratitude_entry(entry_id)
            
            # Test delete
            self.test_delete_gratitude_entry(entry_id)
        
        # Test error cases
        self.test_update_nonexistent_entry()
        self.test_delete_nonexistent_entry()
        self.test_create_invalid_entry()
        
        # Cleanup any remaining entries
        self.cleanup_created_entries()
        
        # Print final results
        print("\n" + "=" * 60)
        print(f"📊 Final Results: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed! API is working correctly.")
            return 0
        else:
            print(f"⚠️  {self.tests_run - self.tests_passed} tests failed.")
            return 1

def main():
    tester = DailyAffirmationAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())