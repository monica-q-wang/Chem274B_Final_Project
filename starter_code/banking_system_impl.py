from banking_system import BankingSystem


class BankingSystemImpl(BankingSystem):

    def __init__(self):
        # TODO: implement
        super().__init__()
        self.accounts = {}
        self.outgoing = {}
        self.timestamp = {}
        self.cashback = []
        self.payments = {}
        self.paymentcounter = 0

    def create_account(self, timestamp: int, account_id: str) -> bool:
        self._process_cashbacks(timestamp)

        if not account_id in self.accounts:
            self.accounts[account_id] = 0
            self.outgoing[account_id] = 0
            return True
        return False
    
    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        self._process_cashbacks(timestamp)
    
        if account_id in self.accounts:
            self.accounts[account_id] += amount
            return self.accounts[account_id]
        return None
    
    def transfer(self, timestamp: int, source_account_id: str, target_account_id: str, amount: int) -> int | None:
        self._process_cashbacks(timestamp)
            
        if source_account_id in self.accounts and target_account_id in self.accounts:
            if source_account_id != target_account_id and self.accounts[source_account_id] >= amount:
                self.accounts[source_account_id] -= amount
                self.accounts[target_account_id] += amount
                self.outgoing[source_account_id] += amount
                return self.accounts[source_account_id]
        return None

    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        self._process_cashbacks(timestamp)

        id_outgoing = []
        sorted_accounts = sorted(self.outgoing.items(), key=lambda item: (-item[1], item[0]))
        for account_id, total_outgoing in sorted_accounts[:n]:
            id_outgoing.append(f"{account_id}({total_outgoing})")
        return id_outgoing

    def pay(self, timestamp: int, account_id: str, amount: int) -> str | None:
        self._process_cashbacks(timestamp) # Process any pending cashbacks before making a new payment
        
        if account_id not in self.accounts or self.accounts[account_id] < amount:
            return None
        
        self.accounts[account_id] -= amount # Withdraw the amount from the account balance
        self.outgoing[account_id] += amount # Update the total outgoing amount for the account, so it is included in top_spenders
        self.paymentcounter += 1  # Increment the payment counter to generate a unique payment ID
        payment_id = f"payment{self.paymentcounter}"  # Generates a unique payment ID based on the withdrawal amounts
       
        self.payments[payment_id] = { 
            "account_id": account_id,
            "cashback_amount": (amount * 2) // 100,
            "status": "IN_PROGRESS"
        }
        self.cashback.append((timestamp + 86400000, payment_id))
        return payment_id

    # This method processes any pending cashbacks that are due at or before the current timestamp.
    def _process_cashbacks(self, current_timestamp: int) -> None:
        while self.cashback and self.cashback[0][0] <= current_timestamp: # Check if there are any pending cashbacks that are due at or before the current timestamp
            due_time, payment_id = self.cashback.pop(0) # Remove the cashback
            payment = self.payments[payment_id] # Retrieve the payment information for the cashback
            self.accounts[payment["account_id"]] += payment["cashback_amount"]
            payment["status"] = "CASHBACK_RECEIVED"
            

    def get_payment_status(self, timestamp: int, account_id: str, payment_id: str) -> str | None:
        self._process_cashbacks(timestamp) # Process any pending cashbacks before checking the payment status
        if payment_id not in self.payments or account_id not in self.accounts or self.payments[payment_id]["account_id"] != account_id:
            return None
        return self.payments[payment_id]["status"]

    def merge_accounts(self, timestamp: int, account_id_1: str, account_id_2: str) -> bool:
                self.timestamp[timestamp] = ("transfer", f'{account_id_1}', f'{account_id_2}')
                
                if account_id_1 != account_id_2 and account_id_1 in self.accounts and account_id_2 in self.accounts:
                    for payment in self.payments.values():
                        if payment["account_id"] == account_id_2:
                            payment["account_id"] = account_id_1
                    self._process_cashbacks(timestamp)
                    self.accounts[account_id_1] += self.accounts[account_id_2]
                    self.outgoing[account_id_1] += self.outgoing[account_id_2]
                    self.accounts.pop(account_id_2)
                    self.outgoing.pop(account_id_2)
                    return True
                
                return False
