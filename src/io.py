import toml
import logging
from src.account import Account

class Config:
    def __init__(self, use_infinite: bool, usage_threshold_gb: int)-> None:
        self.use_infinite = use_infinite
        self.usage_threshold_gb = usage_threshold_gb

def load_config()-> Config:
    with open("accounts.toml", "r") as f:
        config = toml.load(f)
    return Config(config["config"]["use_infinite"], int(config["config"]["usage_threshold_gb"]))

def load_accounts()-> list[Account]:
    with open("./accounts.toml", "r") as f:
        accounts = toml.load(f)
        ret: list =  [Account(account["account_id"], account["nickname"], account["password"]) for account in accounts["account"]]
        if len(ret) == 0:
            logging.error("No accounts found. Try to add accounts to accounts.toml")
            exit(1)
        return ret