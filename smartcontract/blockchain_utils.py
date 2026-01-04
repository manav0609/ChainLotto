import os
import json
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

GANACHE_URL = "http://127.0.0.1:7545"   
w3 = Web3(Web3.HTTPProvider(GANACHE_URL))

if not w3.is_connected():
    raise Exception("Failed to connect to Ganache at 127.0.0.1:7545")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONTRACT_JSON_PATH = os.path.join(BASE_DIR, "TicketNFT.json")

if not os.path.exists(CONTRACT_JSON_PATH):
    raise Exception("TicketNFT.json file not found in smartcontract folder")

with open(CONTRACT_JSON_PATH, "r") as f:
    contract_data = json.load(f)

contract_abi = contract_data["abi"]
contract_address = Web3.to_checksum_address(contract_data["address"])

contract = w3.eth.contract(address=contract_address, abi=contract_abi)

ADMIN_PRIVATE_KEY = os.getenv("PRIVATE_KEY")

if not ADMIN_PRIVATE_KEY:
    raise Exception("Admin PRIVATE_KEY not found in .env file")

ADMIN_ADDRESS = w3.eth.account.from_key(ADMIN_PRIVATE_KEY).address

def mint_tickets(event_id, quantity):
    nonce = w3.eth.get_transaction_count(ADMIN_ADDRESS)
    tx = contract.functions.mintTickets(event_id, quantity).build_transaction({
        "from": ADMIN_ADDRESS,
        "nonce": nonce,
        "gas": 5000000,  
        "gasPrice": w3.to_wei('2', 'gwei'),
    })

    signed_tx = w3.eth.account.sign_transaction(tx, ADMIN_PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

    return receipt

def get_next_token_id():
    return contract.functions.nextTokenId().call()

def send_eth_to_user(user_wallet, amount_eth):
    try:
        # Convert to checksum format
        to_address = Web3.to_checksum_address(user_wallet)
    except:
        raise Exception("Invalid wallet address format")

    amount_wei = w3.to_wei(amount_eth, "ether")
    nonce = w3.eth.get_transaction_count(ADMIN_ADDRESS)

    tx = {
        'nonce': nonce,
        'to': to_address,
        'value': amount_wei,
        'gas': 500000,
        'gasPrice': w3.eth.gas_price
    }

    signed = w3.eth.account.sign_transaction(tx, ADMIN_PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)

    return tx_hash.hex()

def get_admin_balance():
    balance_wei = w3.eth.get_balance(ADMIN_ADDRESS)
    return w3.from_wei(balance_wei, "ether")