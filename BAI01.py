from abc import ABC, abstractmethod
class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, account_name):
        self.account_number = account_number
        self._account_name = ""
        self.account_name = account_name
        self.__balance = 0 # Private attribute

    @property
    def balance(self):
        return self.__balance

    @property
    def account_name(self):
        return self._account_name

    @account_name.setter
    def account_name(self, value):
        self._account_name = value.strip().upper()

    def _update_balance(self, amount):
        self.__balance = amount

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name

class SavingsAccount(BaseAccount):
    def __init__(self, account_number, account_name, interest_rate):
        super().__init__(account_number, account_name)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        if amount > 0:
            self._update_balance(self.balance + amount)
            print(f"Nạp tiền thành công: +{amount:,} VND")

    def withdraw(self, amount):
        penalty = amount * 0.02
        total_deduct = amount + penalty
        if self.balance >= total_deduct:
            self._update_balance(self.balance - total_deduct)
            print(f"Rút tiền thành công")
            print(f"Số tiền thực rút: {amount:,} VND")
            print(f"Phí phạt rút trước hạn (2%): {penalty:,} VND")
        else:
            print("Số dư không đủ để thanh toán số tiền và phí phạt")

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._update_balance(self.balance + interest)
        return interest

class CreditAccount(BaseAccount):
    def __init__(self, account_number, account_name, credit_limit):
        super().__init__(account_number, account_name)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        if amount > 0:
            self._update_balance(self.balance + amount)
            print(f"Nạp tiền thành công: +{amount:,} VND")

    def withdraw(self, amount):
        if self.balance - amount >= -self.credit_limit:
            self._update_balance(self.balance - amount)
            print(f"Rút tiền thành công (Sử dụng hạn mức thấu chi)")
            print(f"Số tiền rút: {amount:,} VND")
        else:
            print("Vượt quá hạn mức thấu chi cho phép")

class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5000000:
            reward = amount * 0.01
            print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({reward:,} VND) vào tài khoản")
            return reward
        return 0

class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def __init__(self, account_number, account_name, interest_rate):
        super().__init__(account_number, account_name, interest_rate)

    def deposit(self, amount):
        if amount > 0:
            reward = self.cashback_reward(amount)
            self._update_balance(self.balance + amount + reward)
            print(f"Nạp tiền thành công")

class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}")
        account.withdraw(amount)

class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống Viettel Money]: Đang xử lý giao dịch cho {account.account_name}")
        account.withdraw(amount)

def process_payment(gateway, account, amount):
    try:
        gateway.execute_pay(account, amount)
        print("Xác thực thanh toán bằng Duck Typing thành công")
    except AttributeError:
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp")

def handle_open_account(accounts):
    print("\n--- MỞ TÀI KHOẢN MỚI ---")
    print("1 Savings Account")
    print("2 Credit Account")
    print("3 Hybrid Account")
    type_choice = input("Chọn loại tài khoản (1-3): ")
    
    acc_num = input("Nhập số tài khoản 10 chữ số: ")
    if not BaseAccount.validate_account_number(acc_num):
        print("Số tài khoản không hợp lệ Phải gồm đúng 10 chữ số")
        return None
        
    name = input("Nhập tên chủ tài khoản: ")
    acc = None

    try:
        if type_choice == '1':
            rate = float(input("Nhập lãi suất năm: "))
            acc = SavingsAccount(acc_num, name, rate)
        elif type_choice == '2':
            limit = float(input("Nhập hạn mức tín dụng: "))
            acc = CreditAccount(acc_num, name, limit)
        elif type_choice == '3':
            rate = float(input("Nhập lãi suất năm: "))
            acc = HybridAccount(acc_num, name, rate)
        
        if acc:
            accounts.append(acc)
            print(f"Mở tài khoản thành công")
            return acc
    except ValueError:
        print("Dữ liệu số không hợp lệ")
    return None

def handle_view_info(acc):
    if not acc:
        print("Hệ thống chưa có thông tin tài khoản")
        return
    print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
    print(f"Loại: {type(acc).__name__}")
    print(f"Ngân hàng: {acc.bank_name}")
    print(f"Số tài khoản: {acc.account_number}")
    print(f"Chủ tài khoản: {acc.account_name}")
    print(f"Số dư: {acc.balance:,} VND")
    print(f"MRO: {[c.__name__ for c in type(acc).mro()]}")

def handle_transactions(acc):
    if not acc:
        print("Hệ thống chưa có thông tin tài khoản")
        return
    print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
    print("1 Nạp tiền")
    print("2 Rút tiền")
    mode = input("Chọn giao dịch (1-2): ")
    try:
        amount = float(input("Nhập số tiền: "))
        if mode == '1':
            acc.deposit(amount)
        else:
            acc.withdraw(amount)
        print(f"Số dư hiện tại: {acc.balance:,} VND")
    except ValueError:
        print("Vui lòng nhập con số hợp lệ")

def handle_apply_interest(acc):
    if not acc:
        print("Hệ thống chưa có thông tin tài khoản")
        return
    if hasattr(acc, 'apply_interest'):
        print(f"Số dư trước tính lãi: {acc.balance:,} VND")
        interest = acc.apply_interest()
        print(f"Tiền lãi nhận được: +{interest:,} VND")
        print(f"Số dư mới: {acc.balance:,} VND")
    else:
        print("Tài khoản hiện tại không hỗ trợ tính năng tính lãi")

def handle_overloading(current_acc, accounts):
    if not current_acc or len(accounts) < 2:
        print("Cần ít nhất 2 tài khoản trong hệ thống để thực hiện")
        return
    print("\n--- SO SÁNH & GỘP TÀI KHOẢN ---")
    for i, acc in enumerate(accounts):
        print(f"{i}. {acc.account_name} ({acc.account_number})")
    try:
        idx = int(input("Chọn STT tài khoản đối ứng (B): "))
        other_acc = accounts[idx]
        
        comparison = "NHỎ HƠN" if current_acc < other_acc else "LỚN HƠN HOẶC BẰNG"
        print(f"[Kết quả So sánh]: Số dư tài khoản hiện tại {comparison} tài khoản B")
        
        total = current_acc + other_acc
        print(f"[Kết quả Tổng hợp]: Tổng tiền của cả 2 tài khoản là: {total:,} VND")
    except (ValueError, IndexError):
        print("Lựa chọn tài khoản không hợp lệ")

def handle_duck_typing(acc):
    if not acc:
        print("Hệ thống chưa có thông tin tài khoản")
        return
    print("\n--- THANH TOÁN QUA CỔNG TRUNG GIAN ---")
    print("1 VNPay")
    print("2 Viettel Money")
    choice = input("Chọn cổng (1-2): ")
    try:
        amount = float(input("Nhập số tiền hóa đơn: "))
        gateway = VNPayGateway() if choice == '1' else ViettelMoneyGateway()
        process_payment(gateway, acc, amount)
        print(f"Số dư mới: {acc.balance:,} VND")
    except ValueError:
        print("Vui lòng nhập số tiền hợp lệ")

def main():
    accounts = []
    current_acc = None

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới")
        print("2. Xem thông tin & MRO")
        print("3. Giao dịch Nạp / Rút tiền")
        print("4. Áp dụng lãi suất định kỳ")
        print("5. Gộp tài khoản & So sánh")
        print("6. Thanh toán hóa đơn (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")
        
        choice = input("Chọn chức năng (1-7): ")

        if choice == '1':
            res = handle_open_account(accounts)
            if res: current_acc = res
        elif choice == '2':
            handle_view_info(current_acc)
        elif choice == '3':
            handle_transactions(current_acc)
        elif choice == '4':
            handle_apply_interest(current_acc)
        elif choice == '5':
            handle_overloading(current_acc, accounts)
        elif choice == '6':
            handle_duck_typing(current_acc)
        elif choice == '7':
            print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator")
            break
        else:
            print("Lựa chọn không hợp lệ")

main()