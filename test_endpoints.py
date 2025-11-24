import requests
import json

BASE_URL = "http://localhost:5000"

# Test results storage
results = []

def test_endpoint(method, endpoint, data=None, headers=None, expected_status=None, form_data=False):
    """Test an endpoint and record results"""
    # Add /api prefix for non-root endpoints
    if endpoint and not endpoint.startswith('/'):
        endpoint = '/' + endpoint
    if endpoint and endpoint != "" and not endpoint.startswith('/api'):
        endpoint = '/api' + endpoint
    
    url = f"{BASE_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            if form_data:
                # For form data with JSON in 'data' field
                response = requests.post(url, data=data, headers=headers)
            else:
                response = requests.post(url, json=data, headers=headers)
        elif method == "PUT":
            if form_data:
                response = requests.put(url, data=data, headers=headers)
            else:
                response = requests.put(url, json=data, headers=headers)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers)
        
        status = "✓" if (expected_status is None or response.status_code == expected_status) else "✗"
        results.append({
            "endpoint": endpoint,
            "method": method,
            "status": response.status_code,
            "expected": expected_status,
            "result": status,
            "response": response.json() if response.text else None
        })
        print(f"{status} {method} {endpoint} -> {response.status_code}")
        return response
    except Exception as e:
        results.append({
            "endpoint": endpoint,
            "method": method,
            "error": str(e),
            "result": "✗"
        })
        print(f"✗ {method} {endpoint} -> ERROR: {e}")
        return None

print("=" * 60)
print("TESTING FLASK BACKEND ENDPOINTS")
print("=" * 60)

# 1. Test Health Check
print("\n1. HEALTH CHECK")
print("-" * 60)
test_endpoint("GET", "", expected_status=200)  # Health check is at root, not /api/

# 2. Test Auth Endpoints
print("\n2. AUTH ENDPOINTS")
print("-" * 60)

# Register user 1
print("\nRegistering User 1...")
reg_response = test_endpoint("POST", "/auth/register", 
    data={
        "username": "testuser1",
        "name": "Test User 1",
        "email": "testuser1@example.com",
        "password": "password123"
    }, 
    expected_status=201
)

# Register user 2
print("Registering User 2...")
test_endpoint("POST", "/auth/register",
    data={
        "username": "testuser2",
        "name": "Test User 2",
        "email": "testuser2@example.com",
        "password": "password123"
    },
    expected_status=201
)

# Login user 1
print("\nLogging in User 1...")
login_response = test_endpoint("POST", "/auth/login",
    data={
        "username": "testuser1",
        "password": "password123"
    },
    expected_status=200
)

token1 = None
if login_response and login_response.text:
    token1 = login_response.json().get('token')  # Changed from 'access_token' to 'token'
    print(f"Token 1 obtained: {token1[:20]}..." if token1 else "No token received")

# Login user 2
print("Logging in User 2...")
login_response2 = test_endpoint("POST", "/auth/login",
    data={
        "username": "testuser2",
        "password": "password123"
    },
    expected_status=200
)

token2 = None
if login_response2 and login_response2.text:
    token2 = login_response2.json().get('token')  # Changed from 'access_token' to 'token'
    print(f"Token 2 obtained: {token2[:20]}..." if token2 else "No token received")

# Test invalid login
print("\nTesting invalid login...")
test_endpoint("POST", "/auth/login",
    data={
        "username": "invalid",
        "password": "wrongpass"
    },
    expected_status=404  # Changed from 401 to 404 since user not found
)

# 3. Test User Endpoints (requires authentication)
if token1:
    print("\n3. USER ENDPOINTS")
    print("-" * 60)
    headers = {"Authorization": f"Bearer {token1}"}
    
    print("\nGetting own profile...")
    test_endpoint("GET", "/user/me", headers=headers, expected_status=200)
    
    print("Getting user profile (ID: 2)...")
    test_endpoint("GET", "/user/profile/2", headers=headers, expected_status=200)
    
    print("\nUpdating profile...")
    test_endpoint("PUT", "/user/update-profile",
        data={
            "name": "Updated Name",
            "bio": "This is my bio"
        },
        headers=headers,
        expected_status=200
    )

# 4. Test Post Endpoints
if token1:
    print("\n4. POST ENDPOINTS")
    print("-" * 60)
    headers = {"Authorization": f"Bearer {token1}"}
    
    print("Creating post...")
    import json
    post_response = test_endpoint("POST", "/posts/create",
        data={"data": json.dumps({"content": "This is my first post!"})},
        headers=headers,
        expected_status=201,
        form_data=True
    )
    
    post_id = None
    if post_response and post_response.text:
        post_id = post_response.json().get('post', {}).get('id')
    
    print("Getting feed...")
    test_endpoint("GET", "/posts/feed", headers=headers, expected_status=200)
    
    print("Getting user posts...")
    test_endpoint("GET", "/posts/user/posts/1", headers=headers, expected_status=200)
    
    if post_id:
        print(f"\nGetting post {post_id}...")
        test_endpoint("GET", f"/posts/{post_id}", headers=headers, expected_status=200)
        
        print(f"Liking post {post_id}...")
        test_endpoint("POST", f"/posts/like",
            data={"postId": post_id},
            headers=headers,
            expected_status=200
        )
        
        print(f"Adding comment to post {post_id}...")
        test_endpoint("POST", f"/posts/comments/add",
            data={"postId": post_id, "content": "Great post!"},
            headers=headers,
            expected_status=201
        )

# 5. Test Friend Endpoints
if token1 and token2:
    print("\n5. FRIEND ENDPOINTS")
    print("-" * 60)
    headers1 = {"Authorization": f"Bearer {token1}"}
    headers2 = {"Authorization": f"Bearer {token2}"}
    
    print("\nUser 1 sending friend request to User 2...")
    test_endpoint("POST", "/friends/send-request/2", headers=headers1, expected_status=201)
    
    print("User 2 getting friend requests...")
    test_endpoint("GET", "/friends/requests", headers=headers2, expected_status=200)
    
    print("User 2 accepting friend request from User 1...")
    test_endpoint("POST", "/friends/respond-request",
        data={"senderId": 1, "action": "accepted"},
        headers=headers2,
        expected_status=200
    )
    
    print("User 1 getting friends list...")
    test_endpoint("GET", "/friends/list", headers=headers1, expected_status=200)

# Print summary
print("\n" + "=" * 60)
print("TEST SUMMARY")
print("=" * 60)
total = len(results)
passed = sum(1 for r in results if r.get("result") == "✓")
failed = sum(1 for r in results if r.get("result") == "✗")
print(f"Total Tests: {total}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Success Rate: {(passed/total*100):.1f}%" if total > 0 else "N/A")

# Print detailed results
print("\n" + "=" * 60)
print("DETAILED RESULTS")
print("=" * 60)
for i, result in enumerate(results, 1):
    print(f"\n{i}. {result.get('method', 'N/A')} {result.get('endpoint', 'N/A')}")
    print(f"   Result: {result.get('result', 'N/A')}")
    if 'status' in result:
        print(f"   Status Code: {result['status']}")
    if 'error' in result:
        print(f"   Error: {result['error']}")
    if result.get('response'):
        print(f"   Response: {json.dumps(result['response'], indent=2)[:200]}...")
