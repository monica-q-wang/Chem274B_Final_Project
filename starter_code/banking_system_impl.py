from banking_system import BankingSystem

ONE_DAY_IN_MILLISECONDS = 86400000 # 24 hours = 24 * 60 * 60 * 1000 = 86400000 milliseconds 


class BankingSystemImpl(BankingSystem):

    def __init__(self):
        super().__init__()
        self.accounts = {}          # dictionary {account_id -> current balance}
        self.outgoing = {}          # dictionary {account_id -> total transferred out}
        self.paymentcounter = 0     # number of successful payments 
        self.payments = {}          # dictionary {payment_id → {account_id, cashback_amount, status}}
        self.cashback = []          # list of (due_time, payment_id)
        self.balance_history = {}   # dictionary {id → [(timestamp, balance), ...]} 

    def _record_balance(self, timestamp: int, account_id: str) -> None:
        """Appends the account's current balance to its balance history."""
        self.balance_history[account_id].append((timestamp, self.accounts[account_id]))

    def _process_cashbacks(self, current_timestamp: int) -> None:
        """
        Refunds every cashback due at or before `current_timestamp`.
        Called first in every public method so cashback always lands before
        any other operation at the same timestamp.
        """
        # Check if there are any pending cashbacks that are due at OR before the current timestamp
        while self.cashback and self.cashback[0][0] <= current_timestamp: 
            due_time, payment_id = self.cashback.pop(0) # Remove the cashback

            payment = self.payments[payment_id] # Retrieve the payment information for the cashback
            owner = payment["account_id"] # Retrieve the account_id that should receive the cashback

            self.accounts[owner] += payment["cashback_amount"]
            payment["status"] = "CASHBACK_RECEIVED"
            self._record_balance(due_time, owner)  # Record balance of the account at the current timestamp 


    def create_account(self, timestamp: int, account_id: str) -> bool:
        """
        Should create a new account with the given identifier if it
        doesn't already exist.
        Returns `True` if the account was successfully created or
        `False` if an account with `account_id` already exists.
        """
        self._process_cashbacks(timestamp)

        if account_id in self.accounts:
            return False

        # setting initial conditions of new created bank account 
        self.accounts[account_id] = 0 
        self.outgoing[account_id] = 0
        self.balance_history.setdefault(account_id, [])
        self._record_balance(timestamp, account_id)
        return True 

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        """
        Should deposit the given `amount` of money to the specified
        account `account_id`.
        Returns the balance of the account after the operation has
        been processed.
        If the specified account doesn't exist, should return
        `None`.
        """
        self._process_cashbacks(timestamp)

        if account_id not in self.accounts:
            return None 
        self.accounts[account_id] += amount 
        self._record_balance(timestamp, account_id)
        return self.accounts[account_id] 

    def transfer(self, timestamp: int, source_account_id: str, target_account_id: str, amount: int) -> int | None:
        """
        Should transfer the given amount of money from account
        `source_account_id` to account `target_account_id`.
        Returns the balance of `source_account_id` if the transfer
        was successful or `None` otherwise.
            * Returns `None` if `source_account_id` or
            `target_account_id` doesn't exist.
            * Returns `None` if `source_account_id` and
            `target_account_id` are the same.
            * Returns `None` if account `source_account_id` has
            insufficient funds to perform the transfer.
        """
        self._process_cashbacks(timestamp)

        if source_account_id not in self.accounts or target_account_id not in self.accounts:
            return None
        if source_account_id == target_account_id:
            return None 
        if self.accounts[source_account_id] < amount:
            return None

        # transfers money and records for outgoing and record balances
        self.accounts[source_account_id] -= amount
        self.accounts[target_account_id] += amount
        self.outgoing[source_account_id] += amount 
        self._record_balance(timestamp, source_account_id)
        self._record_balance(timestamp, target_account_id)
        return self.accounts[source_account_id]

    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        """
        Should return the identifiers of the top `n` accounts with
        the highest outgoing transactions - the total amount of
        money either transferred out of or paid/withdrawn (the
        **pay** operation will be introduced in level 3) - sorted in
        descending order, or in case of a tie, sorted alphabetically
        by `account_id` in ascending order.
        The result should be a list of strings in the following
        format: `["<account_id_1>(<total_outgoing_1>)", "<account_id
        _2>(<total_outgoing_2>)", ..., "<account_id_n>(<total_outgoi
        ng_n>)"]`.
            * If less than `n` accounts exist in the system, then return
            all their identifiers (in the described format).
            * Cashback (an operation that will be introduced in level 3)
            should not be reflected in the calculations for total
            outgoing transactions.
        """
        self._process_cashbacks(timestamp)
        
        id_outgoing = []
        sorted_accounts = sorted(self.outgoing.items(), key=lambda item: (-item[1], item[0])) # sort in descending order 
        for account_id, total_outgoing in sorted_accounts[:n]:
            id_outgoing.append(f"{account_id}({total_outgoing})")
        return id_outgoing

    def pay(self, timestamp: int, account_id: str, amount: int) -> str | None:
        """
        Should withdraw the given amount of money from the specified
        account.
        All withdraw transactions provide a 2% cashback - 2% of the
        withdrawn amount (rounded down to the nearest integer) will
        be refunded to the account 24 hours after the withdrawal.
        If the withdrawal is successful (i.e., the account holds
        sufficient funds to withdraw the given amount), returns a
        string with a unique identifier for the payment transaction
        in this format:
        `"payment[ordinal number of withdraws from all accounts]"` -
        e.g., `"payment1"`, `"payment2"`, etc.
        Additional conditions:
            * Returns `None` if `account_id` doesn't exist.
            * Returns `None` if `account_id` has insufficient funds to
            perform the payment.
            * **top_spenders** should now also account for the total
            amount of money withdrawn from accounts.
            * The waiting period for cashback is 24 hours, equal to
            `24 * 60 * 60 * 1000 = 86400000` milliseconds (the unit for
            timestamps).
            So, cashback will be processed at timestamp
            `timestamp + 86400000`.
            * When it's time to process cashback for a withdrawal, the
            amount must be refunded to the account before any other
            transactions are performed at the relevant timestamp.
        """
        self._process_cashbacks(timestamp)
        
        if account_id not in self.accounts or self.accounts[account_id] < amount:
            return None
            
        self.accounts[account_id] -= amount
        self.outgoing[account_id] += amount 
        self._record_balance(timestamp, account_id)

        self.paymentcounter += 1  # Increment the payment counter to generate a unique payment ID
        payment_id = f"payment{self.paymentcounter}"  # Generates a unique payment ID based on the payment counter

        # record succesful payments for cashback returns after 24 hours 
        self.payments[payment_id] = { 
            "account_id": account_id,
            "cashback_amount": (amount * 2) // 100,
            "status": "IN_PROGRESS"
        }
        self.cashback.append((timestamp + ONE_DAY_IN_MILLISECONDS, payment_id))
        return payment_id

    def get_payment_status(self, timestamp: int, account_id: str, payment_id: str) -> str | None:
        """
        Should return the status of the payment transaction for the
        given `payment`.
        Specifically:
            * Returns `None` if `account_id` doesn't exist.
            * Returns `None` if the given `payment` doesn't exist for
            the specified account.
            * Returns `None` if the payment transaction was for an
            account with a different identifier from `account_id`.
            * Returns a string representing the payment status:
            `"IN_PROGRESS"` or `"CASHBACK_RECEIVED"`.
        """
        self._process_cashbacks(timestamp)

        if account_id not in self.accounts or payment_id not in self.payments: 
            return None 
        if self.payments[payment_id]["account_id"] != account_id:
            return None
        return self.payments[payment_id]["status"]

    def merge_accounts(self, timestamp: int, account_id_1: str, account_id_2: str) -> bool:
        """
        Should merge `account_id_2` into the `account_id_1`.
        Returns `True` if accounts were successfully merged, or
        `False` otherwise.
        Specifically:
            * Returns `False` if `account_id_1` is equal to
            `account_id_2`.
            * Returns `False` if `account_id_1` or `account_id_2`
            doesn't exist.
            * All pending cashback refunds for `account_id_2` should
            still be processed, but refunded to `account_id_1` instead.
            * After the merge, it must be possible to check the status
            of payment transactions for `account_id_2` with payment
            identifiers by replacing `account_id_2` with `account_id_1`.
            * The balance of `account_id_2` should be added to the
            balance for `account_id_1`.
            * `top_spenders` operations should recognize merged accounts
            - the total outgoing transactions for merged accounts should
            be the sum of all money transferred and/or withdrawn in both
            accounts.
            * `account_id_2` should be removed from the system after the
            merge.
        """
        self._process_cashbacks(timestamp) 

        if account_id_1 == account_id_2:
            return False
        if account_id_1 not in self.accounts or account_id_2 not in self.accounts:
            return False

        # transfers account 2 balance and outgoing payments to account 1
        self.accounts[account_id_1] += self.accounts[account_id_2]
        self.outgoing[account_id_1] += self.outgoing[account_id_2]

        # converts all payments for account 2 to be prcoessed for account 1 
        for payment in self.payments.values():
            if payment["account_id"] == account_id_2:
                payment["account_id"] = account_id_1

        self._record_balance(timestamp, account_id_1)
        self.balance_history[account_id_2].append((timestamp, None))  # account 2 no longer exists with 'None' balance 

        del self.accounts[account_id_2]
        del self.outgoing[account_id_2]
        return True
    
    def get_balance(self, timestamp: int, account_id: str, time_at: int) -> int | None:
        """
        Should return the total amount of money in the account
        `account_id` at the given timestamp `time_at`.
        If the specified account did not exist at a given time
        `time_at`, returns `None`.
            * If queries have been processed at timestamp `time_at`,
            `get_balance` must reflect the account balance **after** the
            query has been processed.
            * If the account was merged into another account, the merged
            account should inherit its balance history.
        """
        self._process_cashbacks(timestamp)

        history = self.balance_history.get(account_id) # Retrieves the balance history of the account 
        if not history:
            return None

        # starting from the most recent element checks if it is equal or less than 'time_at' to get the balance from them 
        for entry_timestamp, balance in reversed(history): 
            if entry_timestamp <= time_at:
                return balance 
        return None 
