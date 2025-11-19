import requests
import logging
import json
import re
import time

BASE_URL = "http://10.3.38.8"

def get_user_flow()-> tuple[bool, int]:
    try:
        response = requests.get(f"{BASE_URL}:801/eportal/portal/custom/loadUserFlow", timeout=10)
        match = re.search(r'jsonpReturn\((.*)\);?', response.text)
        if match is None:
            logging.error(f"Failed to get user flow: {response.text}")
            return False, -1
        data = json.loads(match.group(1))
        if data["code"] == 0:
            # logging.error(f"Failed to get user flow: {data["msg"]}, it probably means you have not logged in")
            return False, -1
        return data["user_info"]["userflow"] == "-1", int(data["user_info"]["useflow"])
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to get user flow: {e}")
        return False, -1

def get_user_id()-> int:
    try:
        # 如何评价学校对于这四个字段的处理，只要有值就能查询。。。
        response = requests.get(f"{BASE_URL}:801/eportal/portal/custom/loadUserInfo",
        params={
            "user_account": "666",
            "wlan_user_ip": "666",
            "wlan_user_ipv6": "666",
            "wlan_user_mac": "666"
        }, timeout=10)
        match = re.search(r'jsonpReturn\((.*)\);?', response.text)
        if match is None:
            logging.error(f"Failed to get user id: {response.text}")
            return -1
        data = json.loads(match.group(1))
        if data["code"] == 0:
            # logging.error(f"Failed to get user id: {data["msg"]}, it probably means you have not logged in")
            return -1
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
        logging.info(f"Now logging in: {user_id}")
        match = re.search(r'dr1003\((.*)\)', response.text)
        if match is None:
            logging.error(f"Failed to login: {response.text}")
            return False
        data = json.loads(match.group(1))
        if data["result"] == 1:
            return True
        elif data["msga"] == "clientip online":
            current_user = get_user_id()
            if current_user == user_id:
                logging.warning(f"You have already logged in as {user_id}")
                return True
            else:
                logging.error(f"Login failed: Server reports '{current_user}' is already online, but you tried to login as '{user_id}'.")
                return False
        else:
            logging.error(f"Failed to login: {user_id}, it seems that you have wrong username or password")
            return False
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to login: {e}")
        return False


def get_session_id()-> tuple[str, int]:
    user_id = get_user_id()
    if user_id == -1:
        return "0.0.0.0", -1
    # 我都不知道你这么多字段是打算防谁？抓一下包一大堆，结果大部分都没用
    try:
        # Try to get session info
        response = requests.get(
            f"{BASE_URL}:801/eportal/portal/custom/loadOnlineDevice",
            params={
                "callback": "dr1004",
            },
            timeout=10
        )
        
        match = re.search(r'dr1004\((.*)\);?', response.text)
        if match is None:
            logging.error(f"Failed to get session id: {response.text}")
            return "0.0.0.0", -1
            
        data = json.loads(match.group(1))
        if data.get("result") == "ok" or data.get("code") == 1:
            devices = data.get("data", [])
            if not devices:
                return "0.0.0.0", -1
            for device in devices:
                if device.get("loginmac") == "000000000000":
                    return device["loginip"], int(device["sessionid"])
            
            return "0.0.0.0", -1
        else:
            # logging.error(f"Failed to load online devices: {data.get('msg')}")
            return "0.0.0.0", -1
            
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to get session id: {e}")
        return "0.0.0.0", -1

def logout()-> bool:
    ip, session_id = get_session_id()
    if session_id == -1:
        # logging.warning("No active session found or failed to get session ID.")
        return False

    user_id = get_user_id()

    try:
        response = requests.get(
            f"{BASE_URL}:801/eportal/portal/custom/offlineUserDevice",
            params={
                "callback": "dr1005",
                "wlan_user_ip": ip,
                "sessionid": session_id,
            },
            timeout=10
        )

        match = re.search(r'dr1005\((.*)\);?', response.text)
        if match is None:
            logging.error(f"Failed to logout: {response.text}")
            return False

        data = json.loads(match.group(1))
        if data.get("result") == "ok" or data.get("code") == 1:
            # Wait for logout to propagate
            for _ in range(20):
                if get_user_id() == -1:
                    logging.info("Logged out successfully")
                    return True
                time.sleep(0.5)
            logging.warning("Logout request sent but server still reports online after 10s.")
            return True
        else:
            logging.error(f"Failed to logout: {data.get('msg')}")
            return False

    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to logout: {e}")
        return False

def is_logged_in()-> bool:
    return get_user_id() != -1