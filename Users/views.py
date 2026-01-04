from django.shortcuts import render, redirect
from django.contrib import messages
from Admins.models import LotteryRound, LotteryTicket
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import UserWallet
import json
from django.conf import settings
from django.contrib.auth.decorators import login_required

# Create your views here.
def userhome(request):
    user = request.user
    return render(request, 'User/userhome.html', {'user':user})

def active_lotteries(request):
    lotteries = LotteryRound.objects.filter(status="ACTIVE")

    lottery_data = []
    for lottery in lotteries:
        total = lottery.max_tickets
        sold = lottery.tickets.filter(is_sold=True).count()
        available = total - sold

        lottery_data.append({
            "lottery": lottery,
            "total": total,
            "sold": sold,
            "available": available
        })

    return render(
        request,
        "User/active_lotteries.html",
        {"lotteries": lottery_data}
    )

@csrf_exempt
def save_wallet_address(request):
    if request.method == "POST":
        data = json.loads(request.body)
        wallet = data.get("wallet")

        if not wallet:
            return JsonResponse({"error": "No wallet address"}, status=400)

        UserWallet.objects.update_or_create(
            user=request.user,
            defaults={"wallet_address": wallet}
        )

        return JsonResponse({"success": True})

    return JsonResponse({"error": "Invalid request"}, status=400)

def connect_wallet(request):
    return render(request, "User/connect_wallet.html")

def buy_ticket(request, lottery_id):
    lottery = LotteryRound.objects.get(id=lottery_id)

    if request.method == "GET":
        return render(
            request,
            "User/buy_ticket.html",
            {
                "lottery": lottery,
                "admin_address": settings.ADMIN_ADDRESS
            }
        )

    if lottery.status != "ACTIVE":
        messages.error(request, "Lottery is not active")
        return redirect("active_lotteries")

    ticket = LotteryTicket.objects.filter(
        lottery=lottery,
        is_sold=False
    ).first()

    if not ticket:
        messages.error(request, "No tickets available")
        return redirect("active_lotteries")

    ticket.is_sold = True
    ticket.owner = request.user
    ticket.save()

    messages.success(
        request,
        f"Ticket #{ticket.token_id} purchased successfully"
    )

    return redirect("userhome")

@login_required
def my_tickets(request):
    tickets = LotteryTicket.objects.filter(
        owner=request.user
    ).select_related("lottery").order_by("-lottery__created_at")

    return render(
        request,
        "User/my_tickets.html",
        {"tickets": tickets}
    )

def winner_announcement(request, lottery_id):
    lottery = LotteryRound.objects.get(id=lottery_id)

    return render(
        request,
        "User/winner_announcement.html",
        {"lottery": lottery}
    )