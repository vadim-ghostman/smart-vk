"""
Quick API test script
"""
import requests
import json

BASE_URL = "http://localhost:8000/api"


def test_workflow():
    """Test basic workflow"""

    # 1. Login as admin
    print("1. Logging in as admin...")
    login_response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": "admin@smartvk.sk",
            "password": "admin123"
        }
    )

    if login_response.status_code != 200:
        print(f"Login failed: {login_response.text}")
        return

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"✓ Logged in successfully")

    # 2. Get current user
    print("\n2. Getting current user info...")
    me_response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    print(f"✓ Current user: {me_response.json()['email']}")

    # 3. List organizations
    print("\n3. Listing organizations...")
    orgs_response = requests.get(f"{BASE_URL}/organizations", headers=headers)
    orgs = orgs_response.json()
    if orgs:
        org_id = orgs[0]["id"]
        print(f"✓ Found {len(orgs)} organization(s)")
        print(f"  Organization: {orgs[0]['name']} (ID: {org_id})")
    else:
        print("No organizations found")
        return

    # 4. Create a VK
    print("\n4. Creating a VK...")
    vk_response = requests.post(
        f"{BASE_URL}/vks",
        headers=headers,
        json={
            "organization_id": org_id,
            "title": "Test VK - Software Developer Position",
            "code": "VK-2025-001",
            "header_json": {
                "position": "Software Developer",
                "department": "IT Department",
                "location": "Bratislava",
                "deadline": "2025-10-31"
            },
            "start_date": "2025-10-15",
            "end_date": "2025-10-31"
        }
    )

    if vk_response.status_code == 201:
        vk = vk_response.json()
        vk_id = vk["id"]
        print(f"✓ Created VK: {vk['title']} (ID: {vk_id})")
    else:
        print(f"Failed to create VK: {vk_response.text}")
        return

    # 5. Create evaluation criteria
    print("\n5. Creating evaluation criteria...")
    criteria_data = [
        {"name": "Professional Knowledge", "max_points": 25, "order_index": 1},
        {"name": "Communication Skills", "max_points": 25, "order_index": 2},
        {"name": "Problem Solving", "max_points": 25, "order_index": 3},
    ]

    for criterion in criteria_data:
        criterion["vk_id"] = vk_id
        crit_response = requests.post(
            f"{BASE_URL}/evaluations/criteria",
            headers=headers,
            json=criterion
        )
        if crit_response.status_code == 201:
            print(f"  ✓ Created criterion: {criterion['name']}")

    # 6. Create a test bank
    print("\n6. Creating a test bank...")
    test_response = requests.post(
        f"{BASE_URL}/tests/banks",
        headers=headers,
        json={
            "organization_id": org_id,
            "owner_user_id": me_response.json()["id"],
            "subject": "Programming",
            "title": "Python Programming Test",
            "version": 1,
            "status": "published",
            "questions": [
                {
                    "question_order": 1,
                    "type": "single_choice",
                    "prompt": "What is the output of: print(type([]))?",
                    "points": 10,
                    "choices": [
                        {"choice_label": "A", "choice_text": "<class 'list'>", "is_correct": True},
                        {"choice_label": "B", "choice_text": "<class 'dict'>", "is_correct": False},
                        {"choice_label": "C", "choice_text": "<class 'tuple'>", "is_correct": False},
                        {"choice_label": "D", "choice_text": "<class 'set'>", "is_correct": False},
                    ]
                },
                {
                    "question_order": 2,
                    "type": "single_choice",
                    "prompt": "Which keyword is used to define a function in Python?",
                    "points": 10,
                    "choices": [
                        {"choice_label": "A", "choice_text": "function", "is_correct": False},
                        {"choice_label": "B", "choice_text": "def", "is_correct": True},
                        {"choice_label": "C", "choice_text": "func", "is_correct": False},
                        {"choice_label": "D", "choice_text": "define", "is_correct": False},
                    ]
                }
            ]
        }
    )

    if test_response.status_code == 201:
        test = test_response.json()
        test_id = test["id"]
        print(f"✓ Created test bank: {test['title']} (ID: {test_id})")
    else:
        print(f"Failed to create test: {test_response.text}")
        return

    # 7. Assign test to VK
    print("\n7. Assigning test to VK...")
    assignment_response = requests.post(
        f"{BASE_URL}/tests/assignments",
        headers=headers,
        json={
            "vk_id": vk_id,
            "test_bank_id": test_id,
            "timer_seconds": 1800,  # 30 minutes
            "passing_score": 15,  # 15 out of 20 points
        }
    )

    if assignment_response.status_code == 201:
        assignment = assignment_response.json()
        print(f"✓ Assigned test to VK (Assignment ID: {assignment['id']})")
    else:
        print(f"Failed to assign test: {assignment_response.text}")

    # 8. Create a candidate
    print("\n8. Creating a candidate...")
    candidate_response = requests.post(
        f"{BASE_URL}/candidates",
        headers=headers,
        json={
            "vk_id": vk_id,
            "person": {
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "phone": "+421901234567"
            }
        }
    )

    if candidate_response.status_code == 201:
        candidate = candidate_response.json()
        candidate_id = candidate["id"]
        print(f"✓ Created candidate: {candidate['person']['first_name']} {candidate['person']['last_name']}")
        print(f"  Registration code: {candidate['registration_code']}")
    else:
        print(f"Failed to create candidate: {candidate_response.text}")

    print("\n" + "="*60)
    print("✓ Basic workflow completed successfully!")
    print("="*60)
    print(f"\nVK ID: {vk_id}")
    print(f"Test Bank ID: {test_id}")
    if 'candidate_id' in locals():
        print(f"Candidate ID: {candidate_id}")
    print("\nYou can now:")
    print("- Start a test attempt for the candidate")
    print("- Submit answers")
    print("- Add commission scores")
    print("- Generate evaluation summary")
    print("\nAPI Documentation: http://localhost:8000/docs")


if __name__ == "__main__":
    try:
        test_workflow()
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to API. Make sure it's running on http://localhost:8000")
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
