from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import AccountType, BankAccount, Transaction

@admin.register(AccountType)
class AccountTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'minimum_balance', 'annual_interest_rate', 'max_withdrawal_limit', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name']

@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ['user', 'account_number', 'account_type', 'balance', 'is_active', 'created_at']
    list_filter = ['account_type', 'is_active', 'created_at']
    search_fields = ['user__username', 'user__email', 'account_number']
    readonly_fields = ['account_number', 'created_at', 'updated_at']

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'account', 'transaction_type', 'amount', 'balance_after', 'timestamp']
    list_filter = ['transaction_type', 'timestamp']
    search_fields = ['transaction_id', 'account__user__username', 'account__account_number']
    readonly_fields = ['transaction_id', 'timestamp']
    date_hierarchy = 'timestamp'

# Extend User admin to show bank account info
class BankAccountInline(admin.StackedInline):
    model = BankAccount
    can_delete = False

class CustomUserAdmin(UserAdmin):
    inlines = (BankAccountInline,)

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
