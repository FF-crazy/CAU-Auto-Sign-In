import requests
import logging
import src.network as network
import src.io as io
import src.account as account

def help()-> None:
    print("Usage:  uv run main.py [command]")
    print("Commands:")
    print("  help - Show this help message")
    print("  now - Show current account logging in")
    print("  logout - Log out your account anyway")
    print("  auto-select - Choose the best one account to log in")
    print("  login [NUMBER] - Login the account you chosen whatever it meets conditions or not")

def now()-> None:
   if network.get_user_id() == -1:
       logging.error("You are not logged in")
       exit(1)
   accounts: list[account.Account] = io.load_accounts()
   for account in accounts:
       if account.account_id == network.get_user_id():
           print(f"Now logging in: {account.nickname}  {account.account_id} with data info: {network.get_user_flow()[1]}MB")
           exit(0)
   logging.error("It seems that the account you are logging in is not in the accounts.toml")
   exit(1)

def logout()-> None:
    if network.get_user_id() == -1:
       logging.error("You are not logged in")
       exit(1)
    print("Logging out: ", network.get_user_id())
    if not network.logout():
        logging.error("Failed to logout")
        exit(1)
    print("Logged out successfully")

def auto_select()-> None:
    accounts = io.load_accounts()
    if len(accounts) == 0:
        logging.error("No accounts found. Try to add accounts to accounts.toml")
        exit(1)
    flag: bool = False
    if network.is_logged_in():
        logging.warning("You are already logged in. Logging out...")
        network.logout()

    for account in accounts:
        if not network.login(account.account_id, account.password):
            logging.error(f"Failed to login: {account.account_id} with nickname {account.nickname}, please check your username and password")
            continue
        data_info = network.get_user_flow()
        account.set_data_info(data_info)
        if account.is_available():
            print(f"Choosing account: {account.nickname}  {account.account_id} with data info:  unlimited usage: {data_info[0]}, used: {data_info[1]}MB")
            flag = True
            break
        else:
            network.logout()
            logging.info(f"Account {account.account_id} is not available, skipping")
        if not flag:
            logging.error("No available accounts found. Try to add accounts to accounts.toml")
            exit(1)

def login(account_id: int)-> None:
    accounts = io.load_accounts()
    if account_id < 0 or account_id >= len(accounts):
        logging.error(f"Invalid account id: {account_id}, should be in [0, {len(accounts)})")
        exit(1)
    if network.is_logged_in():
        logging.warning("You are already logged in. Logging out...")
        network.logout()
    account = accounts[account_id]
    print("Logging in: ", account.account_id)
    if not network.login(account.account_id, account.password):
        logging.error(f"Failed to login: {account.account_id} with nickname {account.nickname}, please check your username and password")
        exit(1)
    print("Logged in successfully")