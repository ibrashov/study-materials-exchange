"""Load demo data through the public API: one demo student and three sample PDFs.

Run it after `python -m backend.app.db.seed` (courses and categories) while the backend is running:

    DEMO_STUDENT_PASSWORD='<choose 12+ characters>' .venv/bin/python seed/load_demo.py

Settings (environment variables):
    DEMO_API_URL           default http://127.0.0.1:8000/api
    DEMO_STUDENT_EMAIL     default demo.student@example.com
    DEMO_STUDENT_NAME      default Demo Student
    DEMO_STUDENT_PASSWORD  asked for if not set; never stored in the repository

The script is safe to run again: an existing account is reused and a material whose
title is already in the library is skipped.
"""
import json
import os
import sys
from getpass import getpass
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent / 'sample_materials'


def main() -> int:
    api = os.environ.get('DEMO_API_URL', 'http://127.0.0.1:8000/api').rstrip('/')
    email = os.environ.get('DEMO_STUDENT_EMAIL', 'demo.student@example.com')
    name = os.environ.get('DEMO_STUDENT_NAME', 'Demo Student')
    password = os.environ.get('DEMO_STUDENT_PASSWORD') or getpass('Demo student password (12+ characters): ')

    with httpx.Client(base_url=api, timeout=60) as client:
        registered = client.post('/auth/register', json={'full_name': name, 'email': email, 'password': password})
        if registered.status_code not in (201, 409):
            print(f'Registration failed: HTTP {registered.status_code} {registered.text}')
            return 1
        print('Demo student', 'created' if registered.status_code == 201 else 'already exists', f'({email})')

        login = client.post('/auth/login', json={'email': email, 'password': password})
        if login.status_code != 200:
            print(f'Sign-in failed: HTTP {login.status_code} {login.text}')
            return 1
        headers = {'Authorization': f"Bearer {login.json()['access_token']}"}

        courses = {c['course_code']: c['course_id'] for c in client.get('/courses').json()['items']}
        categories = {c['category_name']: c['category_id'] for c in client.get('/categories').json()['items']}

        for item in json.loads((HERE / 'manifest.json').read_text(encoding='utf-8')):
            if item['course_code'] not in courses or item['category'] not in categories:
                print(f"Skipped {item['title']}: run `python -m backend.app.db.seed` first")
                continue
            found = client.get('/materials', params={'q': item['title'], 'limit': 100}).json()['items']
            if any(m['title'] == item['title'] for m in found):
                print(f"Already in the library: {item['title']}")
                continue
            with open(HERE / item['file'], 'rb') as pdf:
                uploaded = client.post('/materials', headers=headers, files={'file': (item['file'], pdf, 'application/pdf')},
                                       data={'title': item['title'], 'course_id': courses[item['course_code']],
                                             'category_id': categories[item['category']]})
            status = 'Uploaded' if uploaded.status_code == 201 else f'Failed (HTTP {uploaded.status_code} {uploaded.text})'
            print(f"{status}: {item['title']}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
