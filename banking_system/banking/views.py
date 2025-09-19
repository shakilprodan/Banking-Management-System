from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime, timedelta
from .models import BankAccount, Transaction, AccountType
from .forms import UserRegistrationForm, DepositForm, WithdrawForm, AccountTypeForm, TransactionReportForm

def is_staff(user):
    return user.is_staff

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                account_type = form.cleaned_data['account_type']
                BankAccount.objects.create(user=user, account_type=account_type)
                username = form.cleaned_data.get('username')
                messages.success(request, f'Account created for {username}!')
                return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def dashboard(request):
    try:
        account = request.user.bankaccount
        recent_transactions = Transaction.objects.filter(account=account)[:5]
        annual_interest = account.calculate_annual_interest()
        
        context = {
            'account': account,
            'recent_transactions': recent_transactions,
            'annual_interest': annual_interest,
        }
        return render(request, 'banking/dashboard.html', context)
    except BankAccount.DoesNotExist:
        messages.error(request, 'No bank account found for your user.')
        return redirect('register')

@login_required
@user_passes_test(is_staff)
def admin_dashboard(request):
    total_accounts = BankAccount.objects.count()
    total_balance = sum(acc.balance for acc in BankAccount.objects.all())
    recent_transactions = Transaction.objects.all()[:10]
    account_types = AccountType.objects.all()
    
    context = {
        'total_accounts': total_accounts,
        'total_balance': total_balance,
        'recent_transactions': recent_transactions,
        'account_types': account_types,
    }
    return render(request, 'banking/admin_dashboard.html', context)

@login_required
def deposit(request):
    account = get_object_or_404(BankAccount, user=request.user)
    
    if request.method == 'POST':
        form = DepositForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            description = form.cleaned_data['description']
            
            with transaction.atomic():
                account.balance += amount
                account.save()
                
                Transaction.objects.create(
                    account=account,
                    transaction_type='DEPOSIT',
                    amount=amount,
                    balance_after=account.balance,
                    description=description or f'Cash deposit of ${amount}'
                )
            
            messages.success(request, f'Successfully deposited ${amount}')
            return redirect('dashboard')
    else:
        form = DepositForm()
    
    return render(request, 'banking/deposit.html', {'form': form, 'account': account})

@login_required
def withdraw(request):
    account = get_object_or_404(BankAccount, user=request.user)
    
    if request.method == 'POST':
        form = WithdrawForm(request.POST, account=account)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            description = form.cleaned_data['description']
            
            with transaction.atomic():
                account.balance -= amount
                account.save()
                
                Transaction.objects.create(
                    account=account,
                    transaction_type='WITHDRAWAL',
                    amount=amount,
                    balance_after=account.balance,
                    description=description or f'Cash withdrawal of ${amount}'
                )
            
            messages.success(request, f'Successfully withdrew ${amount}')
            return redirect('dashboard')
    else:
        form = WithdrawForm(account=account)
    
    return render(request, 'banking/withdraw.html', {'form': form, 'account': account})

@login_required
def transaction_report(request):
    account = get_object_or_404(BankAccount, user=request.user)
    transactions = Transaction.objects.filter(account=account)
    
    if request.method == 'POST':
        form = TransactionReportForm(request.POST)
        if form.is_valid():
            start_date = form.cleaned_data['start_date']
            end_date = form.cleaned_data['end_date']
            transaction_type = form.cleaned_data['transaction_type']
            
            transactions = transactions.filter(
                timestamp__date__gte=start_date,
                timestamp__date__lte=end_date
            )
            
            if transaction_type:
                transactions = transactions.filter(transaction_type=transaction_type)
    else:
        form = TransactionReportForm(initial={
            'start_date': timezone.now().date() - timedelta(days=30),
            'end_date': timezone.now().date()
        })
    
    return render(request, 'banking/transaction_report.html', {
        'form': form,
        'transactions': transactions,
        'account': account
    })

@login_required
@user_passes_test(is_staff)
def manage_account_types(request):
    if request.method == 'POST':
        form = AccountTypeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account type created successfully!')
            return redirect('manage_account_types')
    else:
        form = AccountTypeForm()
    
    account_types = AccountType.objects.all()
    return render(request, 'banking/manage_account_types.html', {
        'form': form,
        'account_types': account_types
    })

@login_required
def account_settings(request):
    account = get_object_or_404(BankAccount, user=request.user)
    return render(request, 'banking/account_settings.html', {'account': account})

@login_required
@user_passes_test(is_staff)
def apply_interest(request):
    if request.method == 'POST':
        accounts = BankAccount.objects.filter(is_active=True)
        for account in accounts:
            interest = account.calculate_annual_interest()
            if interest > 0:
                with transaction.atomic():
                    account.balance += interest
                    account.save()
                    
                    Transaction.objects.create(
                        account=account,
                        transaction_type='INTEREST',
                        amount=interest,
                        balance_after=account.balance,
                        description=f'Annual interest credit - {account.account_type.annual_interest_rate}%'
                    )
        
        messages.success(request, f'Interest applied to {accounts.count()} accounts')
        return redirect('admin_dashboard')
    
    return render(request, 'banking/apply_interest.html')

# Create your views here.
