from typing import Optional
import src.io as io

class Account:
    def __init__(self, account_id: int, nickname: str, password: str)-> None:
        self.account_id: int = account_id
        self.nickname: str = nickname
        self.password: str = password
        self.data_info:  Optional[tuple[bool, int]] = None

    def __str__(self)-> str:
        return f"Account(account_id={self.account_id}, nickname={self.nickname}, password={self.password}, data_info={self.data_info})"

    def __hash__(self)-> int:
        return hash(self.account_id)

    def __eq__(self, other: object)-> bool:
        if not isinstance(other, Account):
            return False
        return self.account_id == other.account_id

    def set_data_info(self, data_info: tuple[bool, int])-> None:
        self.data_info = data_info

    def is_available(self)-> bool:
        if self.data_info is None:
            return False
        config = io.load_config()
        return self.data_info[0] == -1 or self.data_info[1] < config.usage_threshold_gb * 1000