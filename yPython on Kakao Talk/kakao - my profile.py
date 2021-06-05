"""
y, 2021.1.26
kakao - my profile.py
https://ai-creator.tistory.com/23
"""

import requests

# kakao get my profile
"""
curl -X GET "https://kapi.kakao.com/v1/api/talk/profile" \
     -H "Authorization: Bearer <KAKAO_ACCESS_TOKEN>"
"""

url = 'https://kapi.kakao.com/v1/api/talk/profile'
access_token = '<KAKAO_ACCESS_TOKEN>'

headers = {"Authorization": f"Bearer {access_token}"}
response = requests.post(url, headers=headers)
print(response.status_code)
print(response.json())

"""
403
{'msg': 'insufficient scopes.', 'code': -402, 'api_type': 'TALK_PROFILE', 'required_scopes': ['profile'], 
 'allowed_scopes': ['talk_message']}
401
{'msg': 'this access token does not exist', 'code': -401}
"""
