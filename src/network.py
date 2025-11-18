import requests
import logging
import json
import re

BASE_URL = "http://10.3.38.8"

def get_user_flow()-> tuple[bool, int]:
    try:
        response = requests.get(f"{BASE_URL}:801/eportal/portal/custom/loadUserFlow", timeout=10)
        match = re.search(r'jsonpReturn\((.*)\);?', response.text)
        if match is None:
            logging.error(f"Failed to get user flow: {response.text}")
            return False, -1
        data = json.loads(match.group(1))
        return data["user_info"]["userflow"] == "-1", int(data["user_info"]["useflow"])
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to get user flow: {e}")
        return False, -1

def get_user_id()-> int:
    try:
        # 如何评价学校对于这四个字段的处理，只要有值就能查询。。。
        response = requests.get(f"{BASE_URL}:801/eportal/portal/custom/loadUserInfo?user_account=666&wlan_user_ip=666&wlan_user_ipv6=666&wlan_user_mac=666", timeout=10)
        match = re.search(r'jsonpReturn\((.*)\);?', response.text)
        if match is None:
            logging.error(f"Failed to get user id: {response.text}")
            return -1
        data = json.loads(match.group(1))
        return int(data["data"][0]["account"])
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to get user id: {e}")
        return -1

def login(user_id: int, password: str)-> bool:
    try:
        response = requests.get(f"{BASE_URL}/drcom/login",params={
                "callback": "dr1003",
                "DDDDD": user_id,
                "upass": password,
                "0MKKey": "666" #意义不明的字段
            }, timeout=10)
        match = re.search(r'dr1003\((.*)\)', response.text)
        if match is None:
            logging.error(f"Failed to login: {response.text}")
            return False
        data = json.loads(match.group(1))
        if data["result"] == 1:
            return True
        elif data["msga"] == "clientip online":
            logging.warning(f"You have already logged in as {user_id}")
            return True
        else:
            logging.error(f"Failed to login: {user_id}, it seems that you have wrong username or password")
            return False
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to login: {e}")
        return False
def logout()-> bool:
    pass

def main()-> None:
    print("=" * 20)
    print("test")
    print("=" * 20)

if __name__ == "__main__":
    main()