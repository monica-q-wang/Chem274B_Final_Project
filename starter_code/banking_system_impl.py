from banking_system import BankingSystem


class BankingSystemImpl(BankingSystem):

    def __init__(self):
        # TODO: implement
        super().__init__()
        self.accounts = {}
        self.timestamp = {}
        self.outgoing = {}

    # TODO: implement interface methods here
    def create_account(self, timestamp: int, account_id: str) -> bool:
        self.timestamp[timestamp] = account_id
    
        if not account_id in self.accounts:
            self.accounts[account_id] = 0
            self.outgoing[account_id] = 0
            return True
        return False
    
    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        self.timestamp[timestamp] = account_id
    
        if account_id in self.accounts:
            self.accounts[account_id] += amount
            return self.accounts[account_id]
        return None
    
    def transfer(self, timestamp: int, source_account_id: str, target_account_id: str, amount: int) -> int | None:
        self.timestamp[timestamp] = source_account_id
            
        if source_account_id in self.accounts and target_account_id in self.accounts:
            if source_account_id != target_account_id and self.accounts[source_account_id] >= amount:
                self.accounts[source_account_id] -= amount
                self.accounts[target_account_id] += amount
                self.outgoing[source_account_id] += amount
                return self.accounts[source_account_id]
        return None

    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        self.timestamp[timestamp] = "top_spenders"
        ranked = sorted(self.outgoing.items(), key=lambda item: (-item[1], item[0]))
        return [f"{acc_id}({total})" for acc_id, total in ranked[:n]]