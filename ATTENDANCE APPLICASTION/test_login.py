import requests, json
url = 'http://127.0.0.1:5000/api/login'
payload = {"email": "250893131044.ce24@sltiet.edu.in", "password": "sltiet@123"}
try:
    r = requests.post(url, json=payload, timeout=5)
    print('Status:', r.status_code)
    print('Response:', r.text)
except Exception as e:
    print('Error:', e)
