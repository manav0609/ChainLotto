from solcx import compile_standard, install_solc
import json
import os

install_solc("0.8.0")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, "ticket.sol"), "r") as f:
    contract_source = f.read()

compiled = compile_standard(
    {
        "language": "Solidity",
        "sources": {"ticket.sol": {"content": contract_source}},
        "settings": {
            "outputSelection": {
                "*": {"*": ["abi", "evm.bytecode"]}
            }
        },
    },
    solc_version="0.8.0",
)

with open(os.path.join(BASE_DIR, "TicketNFT_compile_output.json"), "w") as f:
    json.dump(compiled, f, indent=2)

abi = compiled["contracts"]["ticket.sol"]["TicketNFT"]["abi"]
bytecode = compiled["contracts"]["ticket.sol"]["TicketNFT"]["evm"]["bytecode"]["object"]

with open(os.path.join(BASE_DIR, "TicketNFT.json"), "w") as f:
    json.dump({"abi": abi, "bytecode": bytecode, "address": ""}, f, indent=2)

print("Compilation successful! File saved as TicketNFT.json")
