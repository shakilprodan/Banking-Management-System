from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal
import uuid

class AccountType(models.Model):
    name = models.CharField(max_length=50, unique=True)
    minimum_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    annual_interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    max_withdrawal_limit = models.DecimalField(max_digits=12, decimal_places=2, default=10000)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class BankAccount(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    account_number = models.CharField(max_length=12, unique=True, editable=False)
    account_type = models.ForeignKey(AccountType, on_delete=models.CASCADE)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.account_number:
            self.account_number = str(uuid.uuid4().int)[:12]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} - {self.account_number}"

    def can_withdraw(self, amount):
        return (self.balance - amount) >= self.account_type.minimum_balance

    def calculate_annual_interest(self):
        return (self.balance * self.account_type.annual_interest_rate) / 100

class Transaction(models.Model):
    TRANSACTION_TYPES = [
        ('DEPOSIT', 'Deposit'),
        ('WITHDRAWAL', 'Withdrawal'),
        ('INTEREST', 'Interest'),
        ('TRANSFER', 'Transfer'),
    ]
    
    account = models.ForeignKey(BankAccount, on_delete=models.CASCADE)
    transaction_id = models.CharField(max_length=20, unique=True, editable=False)
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    balance_after = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            import random
            self.transaction_id = f"TXN{random.randint(100000, 999999)}{self.pk or 1}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.transaction_id} - {self.transaction_type} - ${self.amount}"

    class Meta:
        ordering = ['-timestamp']

# Create your models here.
