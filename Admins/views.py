from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils import timezone
from .models import LotteryRound, LotteryTicket, AdminAuditLog, SmartContractRecord
from smartcontract.blockchain_utils import mint_tickets, send_eth_to_user,  get_admin_balance, get_next_token_id
import random
from Users.models import UserWallet
from .utils import log_admin_action, get_app_settings
from django.db.models import Count

def adminhome(request):
    users = User.objects.filter(is_staff=False, is_superuser=False) 
    return render(request, "Admin/adminhome.html", {"users": users})

def admin_update_userstatus(request, user_id):
    try:
        user = User.objects.get(id=user_id)
        
        user.is_active = not user.is_active
        user.save()

        if user.is_active:
            messages.success(request, f"User {user.username} has been activated.")
        else:
            messages.success(request, f"User {user.username} has been deactivated.")
        
        return redirect('adminhome')  # Redirect back to the admin home page
    except User.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('adminhome')
    
def create_lottery_round(request):
    if request.method == "POST":
        title = request.POST.get("title")
        ticket_price = request.POST.get("ticket_price")
        max_tickets = request.POST.get("max_tickets")
        start_time = request.POST.get("start_time")
        end_time = request.POST.get("end_time")

        LotteryRound.objects.create(
            title=title,
            ticket_price=ticket_price,
            max_tickets=max_tickets,
            start_time=start_time,
            end_time=end_time,
            created_by=request.user
        )

        messages.success(request, "Lottery round created successfully")
        return redirect("adminhome")

    return render(request, "Admin/create_lottery.html")

def manage_lotteries(request):
    lotteries = LotteryRound.objects.all().order_by("-created_at")
    return render(request, "Admin/manage_lotteries.html", {"lotteries": lotteries})

def update_lottery_status(request, lottery_id, new_status):
    lottery = LotteryRound.objects.get(id=lottery_id)

    if lottery.status == "CLOSED":
        messages.error(request, "Closed lottery cannot be modified")
        return redirect("manage_lotteries")

    if new_status == "ACTIVE" and lottery.status == "UPCOMING":

        mint_tickets(lottery.id, lottery.max_tickets)

        last_token_id = get_next_token_id() - 1
        first_token_id = last_token_id - lottery.max_tickets + 1

        for token_id in range(first_token_id, last_token_id + 1):
            LotteryTicket.objects.create(
                lottery=lottery,
                token_id=token_id
            )

        lottery.status = "ACTIVE"
        lottery.save()

        log_admin_action(
            request.user,
            "ACTIVATE_LOTTERY",
            f"Lottery '{lottery.title}' activated and "
            f"{lottery.max_tickets} tickets minted "
            f"(Token IDs {first_token_id}–{last_token_id})"
        )

        messages.success(
            request,
            f"Lottery activated & {lottery.max_tickets} tickets minted"
        )
        return redirect("manage_lotteries")

    if new_status == "CLOSED" and lottery.status == "ACTIVE":
        lottery.status = "CLOSED"
        lottery.save()

        log_admin_action(
            request.user,
            "CLOSE_LOTTERY",
            f"Lottery '{lottery.title}' closed"
        )

        messages.success(request, "Lottery closed successfully")
        return redirect("manage_lotteries")

    messages.error(request, "Invalid status change")
    return redirect("manage_lotteries")

def view_lottery_tickets(request, lottery_id):
    lottery = LotteryRound.objects.get(id=lottery_id)
    tickets = lottery.tickets.all().order_by("token_id")

    return render(
        request,
        "Admin/view_tickets.html",
        {"lottery": lottery, "tickets": tickets}
    )

def delete_lottery(request, lottery_id):
    lottery = LotteryRound.objects.get(id=lottery_id)

    if lottery.status == "ACTIVE":
        messages.error(request, "Active lottery cannot be deleted")
        return redirect("manage_lotteries")

    if lottery.tickets.filter(is_sold=True).exists():
        messages.error(request, "Lottery with sold tickets cannot be deleted")
        return redirect("manage_lotteries")

    lottery.delete()
    messages.success(request, "Lottery deleted successfully")
    return redirect("manage_lotteries")

def trigger_winner(request, lottery_id):
    lottery = LotteryRound.objects.get(id=lottery_id)

    if lottery.status != "CLOSED":
        messages.error(request, "Lottery must be closed before selecting winner")
        return redirect("manage_lotteries")

    if lottery.winner_ticket:
        messages.error(request, "Winner already selected for this lottery")
        return redirect("manage_lotteries")

    sold_tickets = LotteryTicket.objects.filter(
        lottery=lottery,
        is_sold=True
    )

    if not sold_tickets.exists():
        messages.error(request, "No tickets sold. Cannot select winner.")
        return redirect("manage_lotteries")

    winner = random.choice(list(sold_tickets))

    lottery.winner_ticket = winner
    lottery.save()

    messages.success(
        request,
        f"Winner selected! Ticket #{winner.token_id}"
    )

    return redirect("manage_lotteries")

def distribute_prize(request, lottery_id):
    lottery = LotteryRound.objects.get(id=lottery_id)

    if not lottery.winner_ticket:
        messages.error(request, "Winner not selected yet")
        return redirect("manage_lotteries")

    if lottery.prize_distributed:
        messages.error(request, "Prize already distributed")
        return redirect("manage_lotteries")

    winner_user = lottery.winner_ticket.owner

    try:
        wallet = UserWallet.objects.get(user=winner_user).wallet_address
    except UserWallet.DoesNotExist:
        messages.error(request, "Winner wallet not found")
        return redirect("manage_lotteries")

    sold_count = lottery.tickets.filter(is_sold=True).count()
    prize_amount = lottery.ticket_price * sold_count

    tx_hash = send_eth_to_user(wallet, float(prize_amount))

    lottery.prize_distributed = True
    lottery.save()

    messages.success(
        request,
        f"Prize sent successfully! TX: {tx_hash}"
    )

    return redirect("manage_lotteries")

def admin_dashboard(request):
    total_lotteries = LotteryRound.objects.count()
    active_lotteries = LotteryRound.objects.filter(status="ACTIVE").count()
    closed_lotteries = LotteryRound.objects.filter(status="CLOSED").count()

    total_tickets = LotteryTicket.objects.count()
    sold_tickets = LotteryTicket.objects.filter(is_sold=True).count()

    eth_collected = 0
    eth_paid = 0

    lotteries = LotteryRound.objects.all()
    for lottery in lotteries:
        sold_count = lottery.tickets.filter(is_sold=True).count()
        eth_collected += float(lottery.ticket_price) * sold_count

        if lottery.prize_distributed:
            eth_paid += float(lottery.ticket_price) * sold_count

    pending_payouts = closed_lotteries - LotteryRound.objects.filter(
        prize_distributed=True
    ).count()

    context = {
        "total_lotteries": total_lotteries,
        "active_lotteries": active_lotteries,
        "closed_lotteries": closed_lotteries,
        "total_tickets": total_tickets,
        "sold_tickets": sold_tickets,
        "eth_collected": eth_collected,
        "eth_paid": eth_paid,
        "pending_payouts": pending_payouts,
    }

    return render(request, "Admin/dashboard.html", context)

def treasury_view(request):
    admin_balance = float(get_admin_balance())

    total_collected = 0
    total_paid = 0

    lotteries = LotteryRound.objects.all()
    for lottery in lotteries:
        sold_count = lottery.tickets.filter(is_sold=True).count()
        collected = float(lottery.ticket_price) * sold_count
        total_collected += collected

        if lottery.prize_distributed:
            total_paid += collected

    net_profit = total_collected - total_paid

    context = {
        "admin_balance": admin_balance,
        "total_collected": total_collected,
        "total_paid": total_paid,
        "net_profit": net_profit,
    }

    return render(request, "Admin/treasury.html", context)

def analytics_report(request):
    report = []

    lotteries = LotteryRound.objects.all().order_by("-created_at")

    total_tickets_sold = 0
    total_revenue = 0
    total_lotteries = lotteries.count()

    for lottery in lotteries:
        sold_count = lottery.tickets.filter(is_sold=True).count()
        revenue = float(lottery.ticket_price) * sold_count

        total_tickets_sold += sold_count
        total_revenue += revenue

        report.append({
            "title": lottery.title,
            "status": lottery.status,
            "ticket_price": lottery.ticket_price,
            "tickets_sold": sold_count,
            "revenue": revenue,
            "winner": (
                lottery.winner_ticket.token_id
                if lottery.winner_ticket else "-"
            ),
            "prize_paid": "Yes" if lottery.prize_distributed else "No",
        })

    context = {
        "report": report,
        "total_lotteries": total_lotteries,
        "total_tickets_sold": total_tickets_sold,
        "total_revenue": total_revenue,
    }

    return render(request, "Admin/analytics.html", context)

def audit_logs(request):
    logs = AdminAuditLog.objects.select_related(
        "admin"
    ).order_by("-timestamp")

    return render(
        request,
        "Admin/audit_logs.html",
        {"logs": logs}
    )

def app_settings_view(request):
    settings_obj = get_app_settings()

    if request.method == "POST":
        settings_obj.platform_fee_percent = request.POST.get(
            "platform_fee_percent"
        )
        settings_obj.max_tickets_per_user = request.POST.get(
            "max_tickets_per_user"
        )
        settings_obj.lottery_enabled = (
            request.POST.get("lottery_enabled") == "on"
        )
        settings_obj.randomness_mode = request.POST.get(
            "randomness_mode"
        )

        settings_obj.save()

        log_admin_action(
            request.user,
            "APP_SETTINGS_UPDATE",
            "Global application settings updated"
        )

        messages.success(request, "App settings updated successfully")
        return redirect("app_settings")

    return render(
        request,
        "Admin/app_settings.html",
        {"settings": settings_obj}
    )

def fraud_monitoring(request):
    suspicious_users = []
    suspicious_wallets = []
    ticket_abuse = (
        LotteryTicket.objects
        .filter(is_sold=True)
        .values("owner", "lottery")
        .annotate(ticket_count=Count("id"))
        .filter(ticket_count__gt=10)  # threshold
    )

    for entry in ticket_abuse:
        suspicious_users.append(entry)

    wallet_abuse = (
        UserWallet.objects
        .values("wallet_address")
        .annotate(user_count=Count("user"))
        .filter(user_count__gt=1)
    )

    suspicious_wallets = wallet_abuse

    context = {
        "ticket_abuse": ticket_abuse,
        "wallet_abuse": suspicious_wallets,
    }

    return render(
        request,
        "Admin/fraud_monitoring.html",
        context
    )

def smart_contract_management(request):
    contracts = SmartContractRecord.objects.all().order_by("-deployed_at")

    return render(
        request,
        "Admin/smart_contracts.html",
        {"contracts": contracts}
    )