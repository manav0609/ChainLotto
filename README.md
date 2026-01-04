### PROJECT NAME


ChainLotto - A Decentralized Lottery Platform

ChainLotto is a blockchain-based lottery system designed to remove the risks of centralized manipulation. Traditional lottery applications rely on centralized databases that can be altered by administrators or malicious insiders. ChainLotto solves this by storing lottery, user, purchase, and winner information securely on the blockchain, ensuring data integrity and smart contract verification. All logic for user registration, lottery creation, ticket purchasing, and winner selection is handled through Solidity smart contracts deployed on the Ethereum network.


### Team Members
Manav Kumar M, 869213850, manavkumarm@csu.fullerton.edu
Ritesh Vinayak Sahukari, 815522958, riteshvinayak9@csu.fullerton.edu


### FEATURES & Feature Description


ADMIN FEATURES

1) Admin Authentication & Authorization: Ensures only verified admins can manage lottery operations securely.

2) Create Lottery Round : Allows admin to define ticket price, limits, and schedule for a new lottery.

3) Manage Lottery Lifecycle : Admin controls transitions between UPCOMING, ACTIVE, and CLOSED states.

4) Secure Ticket Minting on Activation : Automatically mints the full ticket supply on-chain when a lottery becomes ACTIVE.

5) Store Ticket Pool Off-Chain : Saves all minted token IDs in the database for assignment tracking.

6) View Minted Tickets : Admin can inspect each ticket, its state, and current owner.

7) Prevent Invalid State Transitions : System blocks operations like restarting or modifying CLOSED lotteries.

8) Trigger Winner Selection : Admin initiates a fair random winner selection from purchased tickets.

9) Prize Distribution : Allows admin to send ETH winnings directly to the winner’s MetaMask wallet.

10) Treasury Management : Admin can view platform earnings, payouts, balances, and profit metrics.


USER FEATURES

1) User Registration : Users sign up with credentials to create a platform account.

2) Admin-Approval Based Activation : New accounts remain inactive until validated by an admin.

3) MetaMask Connection : Users connect their crypto wallet for blockchain transactions.

4) TH Balance Display : Retrieves and displays live wallet balance from MetaMask.

5) View Active Lotteries : Users can browse only currently ACTIVE lotteries with pricing and availability.

6) Buy Ticket Using MetaMask ETH : Users pay ETH via wallet transaction to purchase lottery tickets.

7) Secure Ticket Assignment : Platform assigns one pre-minted blockchain ticket after a successful purchase.

8) View My Tickets : Users can review all tickets they own across different lotteries.

9) Winner Announcement : Displays winning ticket and reveals whether the user has won.

10) Automatic Reward Receipt : ETH prize is transferred directly to the winner’s MetaMask wallet.


### Steps to execute the Project

1. Create a Ganache Workspace

Step 1: Open Ganache

Step 2: Create New Workspace

Click "New Workspace"

Enter "ChainLotto"

Select "Add Project"

Choose your smart contract project folder:

ChainLotto/smartcontract/

Step 3: Configure RPC Server

Save default settings:

RPC Server: http://127.0.0.1:7545
Network ID: 5777

Step 4: Save Workspace

Click "SAVE WORKSPACE".

Ganache automatically generates Ethereum accounts, each with ETH test balance, public address + private key


### ##############################################################

2. Create a MetaMask Wallet

Step 1: Install MetaMask

Install the MetaMask extension in a browser.

Step 2: Create a New Wallet

Set a password

Save your Secret Recovery Phrase

Wallet creation complete

### ##############################################################

3. Connect MetaMask to Ganache
Step 1: Add a Custom Network

Open MetaMask:

Click Network

Click Add Network

Choose Add a Network Manually

Enter the following:
Network Name ChainLotto
RPC URL	http://127.0.0.1:7545

Chain ID	1337 (or 5777 depending on Ganache Chain ID)

Currency Symbol	ETH

then  Save.

MetaMask is now connected to your Ganache blockchain.

### ##############################################################

4. Import Ganache Accounts Into MetaMask

Ganache gives 10 accounts.
Each has a private key.
You can import them into MetaMask to simulate real users.

Step 1: Copy Ganache Private Key

In Ganache:

Click account Key

Click Copy Private Key

Step 2: Import into MetaMask

In MetaMask:

Click your account -> Import Account

Paste the Ganache private key

The Ganache account (with 100 ETH balance) now appears in MetaMask.

### ##############################################################

On successfull connection with the blockchain let us run these files by following the below steps


Execution Steps


1)  Compile the Smart Contract

Navigate to the smartcontract folder:

cd ChainLotto/smartcontract


Compile the Solidity contract:

python compile_contract.py


2) Deploy the Smart Contract

Run the deployment script:

python deploy_contract.py


Copy the deployed contract address printed in the terminal.
Use this address inside your Django configuration when needed.

3) Install Dependencies

Navigate to the Django project:

cd ..
cd ChainLotto


Install required packages:

pip install django web3

4) Apply Database Migrations

Run initial migrations:

python manage.py migrate

5) Create Superuser

Create an admin user for the Django Admin Panel:

python manage.py createsuperuser


Enter username, email, and password when prompted.

6) Run the Development Server

Start Django:

python manage.py runserver


Access the application in your browser:

http://127.0.0.1:8000