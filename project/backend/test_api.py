import urllib.request
import urllib.parse
import json

with open("test_out.txt", "w", encoding="utf-8") as f:
    f.write("\nRegistering and getting token...\n")
    req = urllib.request.Request("http://127.0.0.1:8000/auth/register", method="POST", data=json.dumps({"name": "Test Python2", "email": "testpython2@example.com", "password": "Password123"}).encode('utf-8'), headers={'Content-Type': 'application/json'})
    
    token = None
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            token = data["access_token"]
            f.write(f"Reg STATUS: {resp.status} {data}\n")
    except urllib.error.HTTPError as e:
        f.write(f"Reg ERROR STATUS: {e.code}\n")
        try:
            err_data = json.loads(e.read().decode())
            f.write(str(err_data) + "\n")
            if "Email already registered" in str(err_data):
                f.write("Already registered, logging in...\n")
                login_data = urllib.parse.urlencode({"username": "testpython2@example.com", "password": "Password123"}).encode('utf-8')
                req = urllib.request.Request("http://127.0.0.1:8000/auth/login", method="POST", data=login_data, headers={'Content-Type': 'application/x-www-form-urlencoded'})
                with urllib.request.urlopen(req) as resp:
                    data = json.loads(resp.read().decode())
                    token = data["access_token"]
                    f.write(f"Login STATUS: {resp.status} {data}\n")
        except Exception as ex:
            f.write(f"Error parsing exception: {ex}\n")
            exit(1)

    f.write("\nAdding Task...\n")
    req = urllib.request.Request("http://127.0.0.1:8000/tasks", method="POST", data=json.dumps({
        "title": "Clean the house",
        "priority": "MEDIUM"
    }).encode('utf-8'), headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {token}'})

    try:
        with urllib.request.urlopen(req) as resp:
            f.write(f"STATUS: {resp.status}\n")
            f.write(f"RESPONSE: {resp.read().decode()}\n")
    except urllib.error.HTTPError as e:
        f.write(f"STATUS: {e.code}\n")
        f.write(f"RESPONSE: {e.read().decode()}\n")
