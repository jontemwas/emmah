#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Mikrotik Remote Access API
Tests all endpoints with proper error handling and validation
"""

import requests
import json
import sys
from datetime import datetime
import uuid

# Get backend URL from frontend .env
BACKEND_URL = "https://ledger-hub-6.preview.emergentagent.com/api"

class APITester:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
        self.created_resources = {
            'users': [],
            'faqs': [],
            'contacts': [],
            'newsletters': [],
            'remote_access': []
        }
    
    def log_test(self, test_name, success, details="", response_data=None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = {
            'test': test_name,
            'status': status,
            'details': details,
            'response_data': response_data
        }
        self.test_results.append(result)
        print(f"{status}: {test_name}")
        if details:
            print(f"   Details: {details}")
        if not success and response_data:
            print(f"   Response: {response_data}")
        print()
    
    def test_root_endpoint(self):
        """Test GET /api/ - Root endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                expected_endpoints = ["users", "contact", "newsletter", "faq", "remote_access", "stats"]
                has_all_endpoints = all(endpoint in str(data.get('endpoints', {})) for endpoint in expected_endpoints)
                
                self.log_test(
                    "Root Endpoint - GET /api/",
                    has_all_endpoints and data.get('message') == "Mikrotik Remote Access API",
                    f"API info returned with {len(data.get('endpoints', {}))} endpoints",
                    data
                )
            else:
                self.log_test("Root Endpoint - GET /api/", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("Root Endpoint - GET /api/", False, f"Exception: {str(e)}")
    
    def test_stats_endpoints(self):
        """Test all stats endpoints"""
        # Test GET /api/stats
        try:
            response = self.session.get(f"{self.base_url}/stats")
            if response.status_code == 200:
                data = response.json()
                required_fields = ['isps', 'vpns', 'user_pro', 'user_free']
                has_all_fields = all(field in data for field in required_fields)
                
                self.log_test(
                    "Stats GET - /api/stats",
                    has_all_fields,
                    f"Stats returned: isps={data.get('isps')}, vpns={data.get('vpns')}, user_pro={data.get('user_pro')}, user_free={data.get('user_free')}",
                    data
                )
            else:
                self.log_test("Stats GET - /api/stats", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("Stats GET - /api/stats", False, f"Exception: {str(e)}")
        
        # Test PUT /api/stats
        try:
            update_data = {
                "isps": 600,
                "vpns": 2500,
                "user_pro": 45000,
                "user_free": 6000
            }
            response = self.session.put(f"{self.base_url}/stats", json=update_data)
            if response.status_code == 200:
                data = response.json()
                updated_correctly = (
                    data.get('isps') == 600 and 
                    data.get('vpns') == 2500 and
                    data.get('user_pro') == 45000 and
                    data.get('user_free') == 6000
                )
                
                self.log_test(
                    "Stats PUT - /api/stats",
                    updated_correctly,
                    f"Stats updated successfully",
                    data
                )
            else:
                self.log_test("Stats PUT - /api/stats", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("Stats PUT - /api/stats", False, f"Exception: {str(e)}")
        
        # Test POST /api/stats/increment
        try:
            response = self.session.post(f"{self.base_url}/stats/increment?field=isps&amount=10")
            if response.status_code == 200:
                data = response.json()
                self.log_test(
                    "Stats INCREMENT - /api/stats/increment",
                    data.get('isps') == 610,  # Should be 600 + 10
                    f"ISPs incremented to {data.get('isps')}",
                    data
                )
            else:
                self.log_test("Stats INCREMENT - /api/stats/increment", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("Stats INCREMENT - /api/stats/increment", False, f"Exception: {str(e)}")
    
    def test_faq_endpoints(self):
        """Test all FAQ endpoints"""
        # Test GET /api/faq - Should return seeded FAQs
        try:
            response = self.session.get(f"{self.base_url}/faq")
            if response.status_code == 200:
                data = response.json()
                has_four_faqs = len(data) == 4
                
                self.log_test(
                    "FAQ GET All - /api/faq",
                    has_four_faqs,
                    f"Found {len(data)} FAQs (expected 4 from seed data)",
                    f"FAQ count: {len(data)}"
                )
            else:
                self.log_test("FAQ GET All - /api/faq", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("FAQ GET All - /api/faq", False, f"Exception: {str(e)}")
        
        # Test POST /api/faq - Create new FAQ
        try:
            new_faq = {
                "question": "Test FAQ Question?",
                "answer": "This is a test FAQ answer for comprehensive API testing.",
                "order": 5
            }
            response = self.session.post(f"{self.base_url}/faq", json=new_faq)
            if response.status_code == 201:
                data = response.json()
                faq_id = data.get('id')
                self.created_resources['faqs'].append(faq_id)
                
                self.log_test(
                    "FAQ POST - /api/faq",
                    data.get('question') == new_faq['question'],
                    f"FAQ created with ID: {faq_id}",
                    data
                )
                
                # Test GET specific FAQ
                get_response = self.session.get(f"{self.base_url}/faq/{faq_id}")
                if get_response.status_code == 200:
                    get_data = get_response.json()
                    self.log_test(
                        "FAQ GET Specific - /api/faq/{id}",
                        get_data.get('id') == faq_id,
                        f"Retrieved FAQ with correct ID",
                        get_data
                    )
                else:
                    self.log_test("FAQ GET Specific - /api/faq/{id}", False, f"Status: {get_response.status_code}")
                
                # Test PUT /api/faq/{id} - Update FAQ
                updated_faq = {
                    "question": "Updated Test FAQ Question?",
                    "answer": "This is an updated test FAQ answer.",
                    "order": 6
                }
                put_response = self.session.put(f"{self.base_url}/faq/{faq_id}", json=updated_faq)
                if put_response.status_code == 200:
                    put_data = put_response.json()
                    self.log_test(
                        "FAQ PUT - /api/faq/{id}",
                        put_data.get('question') == updated_faq['question'],
                        f"FAQ updated successfully",
                        put_data
                    )
                else:
                    self.log_test("FAQ PUT - /api/faq/{id}", False, f"Status: {put_response.status_code}")
                
                # Test DELETE /api/faq/{id}
                delete_response = self.session.delete(f"{self.base_url}/faq/{faq_id}")
                if delete_response.status_code == 204:
                    self.log_test(
                        "FAQ DELETE - /api/faq/{id}",
                        True,
                        f"FAQ deleted successfully"
                    )
                    self.created_resources['faqs'].remove(faq_id)
                else:
                    self.log_test("FAQ DELETE - /api/faq/{id}", False, f"Status: {delete_response.status_code}")
                
            else:
                self.log_test("FAQ POST - /api/faq", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("FAQ POST - /api/faq", False, f"Exception: {str(e)}")
    
    def test_users_endpoints(self):
        """Test all users endpoints"""
        # Test POST /api/users - Create user
        try:
            new_user = {
                "email": f"testuser_{uuid.uuid4().hex[:8]}@example.com",
                "full_name": "John Doe",
                "company": "Test Company Inc",
                "phone": "+1234567890"
            }
            response = self.session.post(f"{self.base_url}/users", json=new_user)
            if response.status_code == 201:
                data = response.json()
                user_id = data.get('id')
                self.created_resources['users'].append(user_id)
                
                self.log_test(
                    "Users POST - /api/users",
                    data.get('email') == new_user['email'],
                    f"User created with ID: {user_id}",
                    data
                )
                
                # Test GET all users
                get_all_response = self.session.get(f"{self.base_url}/users")
                if get_all_response.status_code == 200:
                    users_data = get_all_response.json()
                    self.log_test(
                        "Users GET All - /api/users",
                        len(users_data) >= 1,
                        f"Retrieved {len(users_data)} users",
                        f"User count: {len(users_data)}"
                    )
                else:
                    self.log_test("Users GET All - /api/users", False, f"Status: {get_all_response.status_code}")
                
                # Test GET specific user
                get_response = self.session.get(f"{self.base_url}/users/{user_id}")
                if get_response.status_code == 200:
                    get_data = get_response.json()
                    self.log_test(
                        "Users GET Specific - /api/users/{id}",
                        get_data.get('id') == user_id,
                        f"Retrieved user with correct ID",
                        get_data
                    )
                else:
                    self.log_test("Users GET Specific - /api/users/{id}", False, f"Status: {get_response.status_code}")
                
                # Test duplicate email validation
                duplicate_response = self.session.post(f"{self.base_url}/users", json=new_user)
                if duplicate_response.status_code == 400:
                    self.log_test(
                        "Users Duplicate Email - /api/users",
                        True,
                        f"Correctly rejected duplicate email",
                        duplicate_response.json()
                    )
                else:
                    self.log_test("Users Duplicate Email - /api/users", False, f"Status: {duplicate_response.status_code}")
                
                # Test DELETE user
                delete_response = self.session.delete(f"{self.base_url}/users/{user_id}")
                if delete_response.status_code == 204:
                    self.log_test(
                        "Users DELETE - /api/users/{id}",
                        True,
                        f"User deleted successfully"
                    )
                    self.created_resources['users'].remove(user_id)
                else:
                    self.log_test("Users DELETE - /api/users/{id}", False, f"Status: {delete_response.status_code}")
                
            else:
                self.log_test("Users POST - /api/users", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("Users POST - /api/users", False, f"Exception: {str(e)}")
    
    def test_contact_endpoints(self):
        """Test all contact endpoints"""
        # Test POST /api/contact - Submit inquiry
        try:
            new_inquiry = {
                "name": "Jane Smith",
                "email": f"contact_{uuid.uuid4().hex[:8]}@example.com",
                "subject": "Test Inquiry",
                "message": "This is a test contact inquiry for API testing purposes."
            }
            response = self.session.post(f"{self.base_url}/contact", json=new_inquiry)
            if response.status_code == 201:
                data = response.json()
                inquiry_id = data.get('id')
                self.created_resources['contacts'].append(inquiry_id)
                
                self.log_test(
                    "Contact POST - /api/contact",
                    data.get('email') == new_inquiry['email'],
                    f"Contact inquiry created with ID: {inquiry_id}",
                    data
                )
                
                # Test GET all inquiries
                get_all_response = self.session.get(f"{self.base_url}/contact")
                if get_all_response.status_code == 200:
                    inquiries_data = get_all_response.json()
                    self.log_test(
                        "Contact GET All - /api/contact",
                        len(inquiries_data) >= 1,
                        f"Retrieved {len(inquiries_data)} inquiries",
                        f"Inquiry count: {len(inquiries_data)}"
                    )
                else:
                    self.log_test("Contact GET All - /api/contact", False, f"Status: {get_all_response.status_code}")
                
                # Test GET specific inquiry
                get_response = self.session.get(f"{self.base_url}/contact/{inquiry_id}")
                if get_response.status_code == 200:
                    get_data = get_response.json()
                    self.log_test(
                        "Contact GET Specific - /api/contact/{id}",
                        get_data.get('id') == inquiry_id,
                        f"Retrieved inquiry with correct ID",
                        get_data
                    )
                else:
                    self.log_test("Contact GET Specific - /api/contact/{id}", False, f"Status: {get_response.status_code}")
                
                # Test PATCH status update
                patch_response = self.session.patch(f"{self.base_url}/contact/{inquiry_id}/status?status=in_progress")
                if patch_response.status_code == 200:
                    self.log_test(
                        "Contact PATCH Status - /api/contact/{id}/status",
                        True,
                        f"Status updated to in_progress",
                        patch_response.json()
                    )
                else:
                    self.log_test("Contact PATCH Status - /api/contact/{id}/status", False, f"Status: {patch_response.status_code}")
                
            else:
                self.log_test("Contact POST - /api/contact", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("Contact POST - /api/contact", False, f"Exception: {str(e)}")
    
    def test_newsletter_endpoints(self):
        """Test all newsletter endpoints"""
        # Test POST /api/newsletter - Subscribe
        try:
            subscription = {
                "email": f"newsletter_{uuid.uuid4().hex[:8]}@example.com"
            }
            response = self.session.post(f"{self.base_url}/newsletter", json=subscription)
            if response.status_code == 201:
                data = response.json()
                email = data.get('email')
                self.created_resources['newsletters'].append(email)
                
                self.log_test(
                    "Newsletter POST - /api/newsletter",
                    data.get('email') == subscription['email'],
                    f"Newsletter subscription created for: {email}",
                    data
                )
                
                # Test GET subscribers
                get_response = self.session.get(f"{self.base_url}/newsletter")
                if get_response.status_code == 200:
                    subscribers_data = get_response.json()
                    self.log_test(
                        "Newsletter GET - /api/newsletter",
                        len(subscribers_data) >= 1,
                        f"Retrieved {len(subscribers_data)} active subscribers",
                        f"Subscriber count: {len(subscribers_data)}"
                    )
                else:
                    self.log_test("Newsletter GET - /api/newsletter", False, f"Status: {get_response.status_code}")
                
                # Test duplicate subscription
                duplicate_response = self.session.post(f"{self.base_url}/newsletter", json=subscription)
                if duplicate_response.status_code == 400:
                    self.log_test(
                        "Newsletter Duplicate - /api/newsletter",
                        True,
                        f"Correctly handled duplicate subscription",
                        duplicate_response.json()
                    )
                else:
                    self.log_test("Newsletter Duplicate - /api/newsletter", False, f"Status: {duplicate_response.status_code}")
                
                # Test DELETE unsubscribe
                delete_response = self.session.delete(f"{self.base_url}/newsletter/{email}")
                if delete_response.status_code == 200:
                    self.log_test(
                        "Newsletter DELETE - /api/newsletter/{email}",
                        True,
                        f"Unsubscribed successfully",
                        delete_response.json()
                    )
                    self.created_resources['newsletters'].remove(email)
                else:
                    self.log_test("Newsletter DELETE - /api/newsletter/{email}", False, f"Status: {delete_response.status_code}")
                
            else:
                self.log_test("Newsletter POST - /api/newsletter", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("Newsletter POST - /api/newsletter", False, f"Exception: {str(e)}")
    
    def test_remote_access_endpoints(self):
        """Test all remote access endpoints"""
        # First create a user for remote access testing
        try:
            user_data = {
                "email": f"remoteuser_{uuid.uuid4().hex[:8]}@example.com",
                "full_name": "Remote Access User",
                "company": "Remote Test Co",
                "phone": "+1987654321"
            }
            user_response = self.session.post(f"{self.base_url}/users", json=user_data)
            if user_response.status_code == 201:
                user = user_response.json()
                user_id = user.get('id')
                self.created_resources['users'].append(user_id)
                
                # Test POST /api/remote-access - Create request
                remote_request = {
                    "user_id": user_id,
                    "device_type": "RB4011iGS+",
                    "device_name": "Main Office Router",
                    "ip_address": "192.168.1.1",
                    "vpn_type": "free"
                }
                response = self.session.post(f"{self.base_url}/remote-access", json=remote_request)
                if response.status_code == 201:
                    data = response.json()
                    request_id = data.get('id')
                    self.created_resources['remote_access'].append(request_id)
                    
                    self.log_test(
                        "Remote Access POST - /api/remote-access",
                        data.get('user_id') == user_id,
                        f"Remote access request created with ID: {request_id}",
                        data
                    )
                    
                    # Test GET all requests
                    get_all_response = self.session.get(f"{self.base_url}/remote-access")
                    if get_all_response.status_code == 200:
                        requests_data = get_all_response.json()
                        self.log_test(
                            "Remote Access GET All - /api/remote-access",
                            len(requests_data) >= 1,
                            f"Retrieved {len(requests_data)} requests",
                            f"Request count: {len(requests_data)}"
                        )
                    else:
                        self.log_test("Remote Access GET All - /api/remote-access", False, f"Status: {get_all_response.status_code}")
                    
                    # Test GET user requests
                    get_user_response = self.session.get(f"{self.base_url}/remote-access/user/{user_id}")
                    if get_user_response.status_code == 200:
                        user_requests_data = get_user_response.json()
                        self.log_test(
                            "Remote Access GET User - /api/remote-access/user/{user_id}",
                            len(user_requests_data) >= 1,
                            f"Retrieved {len(user_requests_data)} requests for user",
                            f"User request count: {len(user_requests_data)}"
                        )
                    else:
                        self.log_test("Remote Access GET User - /api/remote-access/user/{user_id}", False, f"Status: {get_user_response.status_code}")
                    
                    # Test GET specific request
                    get_response = self.session.get(f"{self.base_url}/remote-access/{request_id}")
                    if get_response.status_code == 200:
                        get_data = get_response.json()
                        self.log_test(
                            "Remote Access GET Specific - /api/remote-access/{id}",
                            get_data.get('id') == request_id,
                            f"Retrieved request with correct ID",
                            get_data
                        )
                    else:
                        self.log_test("Remote Access GET Specific - /api/remote-access/{id}", False, f"Status: {get_response.status_code}")
                    
                    # Test PATCH status update
                    patch_response = self.session.patch(f"{self.base_url}/remote-access/{request_id}/status?new_status=active")
                    if patch_response.status_code == 200:
                        self.log_test(
                            "Remote Access PATCH Status - /api/remote-access/{id}/status",
                            True,
                            f"Status updated to active",
                            patch_response.json()
                        )
                    else:
                        self.log_test("Remote Access PATCH Status - /api/remote-access/{id}/status", False, f"Status: {patch_response.status_code}")
                    
                    # Test DELETE request
                    delete_response = self.session.delete(f"{self.base_url}/remote-access/{request_id}")
                    if delete_response.status_code == 204:
                        self.log_test(
                            "Remote Access DELETE - /api/remote-access/{id}",
                            True,
                            f"Request deleted successfully"
                        )
                        self.created_resources['remote_access'].remove(request_id)
                    else:
                        self.log_test("Remote Access DELETE - /api/remote-access/{id}", False, f"Status: {delete_response.status_code}")
                    
                else:
                    self.log_test("Remote Access POST - /api/remote-access", False, f"Status: {response.status_code}", response.text)
                
                # Test with non-existent user_id
                invalid_request = {
                    "user_id": str(uuid.uuid4()),
                    "device_type": "RB4011iGS+",
                    "device_name": "Test Router",
                    "vpn_type": "free"
                }
                invalid_response = self.session.post(f"{self.base_url}/remote-access", json=invalid_request)
                if invalid_response.status_code == 404:
                    self.log_test(
                        "Remote Access Invalid User - /api/remote-access",
                        True,
                        f"Correctly rejected non-existent user_id",
                        invalid_response.json()
                    )
                else:
                    self.log_test("Remote Access Invalid User - /api/remote-access", False, f"Status: {invalid_response.status_code}")
                
            else:
                self.log_test("Remote Access User Setup", False, f"Failed to create test user: {user_response.status_code}")
        except Exception as e:
            self.log_test("Remote Access Endpoints", False, f"Exception: {str(e)}")
    
    def test_error_cases(self):
        """Test various error cases"""
        # Test 404 errors
        fake_id = str(uuid.uuid4())
        
        endpoints_404 = [
            f"/users/{fake_id}",
            f"/faq/{fake_id}",
            f"/contact/{fake_id}",
            f"/remote-access/{fake_id}"
        ]
        
        for endpoint in endpoints_404:
            try:
                response = self.session.get(f"{self.base_url}{endpoint}")
                self.log_test(
                    f"404 Error Test - {endpoint}",
                    response.status_code == 404,
                    f"Correctly returned 404 for non-existent resource"
                )
            except Exception as e:
                self.log_test(f"404 Error Test - {endpoint}", False, f"Exception: {str(e)}")
        
        # Test 422 errors (missing required fields)
        try:
            response = self.session.post(f"{self.base_url}/users", json={})
            self.log_test(
                "422 Error Test - Missing Fields",
                response.status_code == 422,
                f"Correctly returned 422 for missing required fields"
            )
        except Exception as e:
            self.log_test("422 Error Test - Missing Fields", False, f"Exception: {str(e)}")
        
        # Test 400 errors (invalid status values)
        try:
            fake_inquiry_id = str(uuid.uuid4())
            response = self.session.patch(f"{self.base_url}/contact/{fake_inquiry_id}/status?status=invalid_status")
            self.log_test(
                "400 Error Test - Invalid Status",
                response.status_code in [400, 404],  # Could be 404 if inquiry doesn't exist
                f"Correctly handled invalid status value"
            )
        except Exception as e:
            self.log_test("400 Error Test - Invalid Status", False, f"Exception: {str(e)}")
    
    def cleanup_resources(self):
        """Clean up any created test resources"""
        print("\n🧹 Cleaning up test resources...")
        
        # Clean up users
        for user_id in self.created_resources['users']:
            try:
                self.session.delete(f"{self.base_url}/users/{user_id}")
            except:
                pass
        
        # Clean up FAQs
        for faq_id in self.created_resources['faqs']:
            try:
                self.session.delete(f"{self.base_url}/faq/{faq_id}")
            except:
                pass
        
        # Clean up remote access requests
        for request_id in self.created_resources['remote_access']:
            try:
                self.session.delete(f"{self.base_url}/remote-access/{request_id}")
            except:
                pass
        
        # Newsletter unsubscribes
        for email in self.created_resources['newsletters']:
            try:
                self.session.delete(f"{self.base_url}/newsletter/{email}")
            except:
                pass
        
        print("✅ Cleanup completed")
    
    def run_all_tests(self):
        """Run all API tests"""
        print(f"🚀 Starting comprehensive API testing for: {self.base_url}")
        print("=" * 80)
        
        # Run all test suites
        self.test_root_endpoint()
        self.test_stats_endpoints()
        self.test_faq_endpoints()
        self.test_users_endpoints()
        self.test_contact_endpoints()
        self.test_newsletter_endpoints()
        self.test_remote_access_endpoints()
        self.test_error_cases()
        
        # Cleanup
        self.cleanup_resources()
        
        # Summary
        print("\n" + "=" * 80)
        print("📊 TEST SUMMARY")
        print("=" * 80)
        
        passed = sum(1 for result in self.test_results if "✅ PASS" in result['status'])
        failed = sum(1 for result in self.test_results if "❌ FAIL" in result['status'])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed} ✅")
        print(f"Failed: {failed} ❌")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if failed > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if "❌ FAIL" in result['status']:
                    print(f"  - {result['test']}: {result['details']}")
        
        return passed, failed, total


if __name__ == "__main__":
    tester = APITester(BACKEND_URL)
    passed, failed, total = tester.run_all_tests()
    
    # Exit with error code if tests failed
    sys.exit(0 if failed == 0 else 1)