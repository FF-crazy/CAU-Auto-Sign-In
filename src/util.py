import requests
import logging

def help()-> None:
    print("Usage:  uv run main.py [command]")
    print("Commands:")
    print("  help - Show this help message")
    print("  now - Show current account logging in")
    print("  logout - Log out your account anyway")
    print("  auto-select - Choose the best one account to log in")
    print("  login [NUMBER] - Login the account you chosen whatever it meets conditions or not")