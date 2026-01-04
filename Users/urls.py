from django.urls import path
from Users.views import *

urlpatterns = [
    path('userhome/', userhome, name='userhome'),
    path("active-lotteries/", active_lotteries, name="active_lotteries"),
    path("save-wallet/", save_wallet_address, name="save_wallet"),
    path("connect-wallet/", connect_wallet, name="connect_wallet"),
    path("buy-ticket/<int:lottery_id>/",buy_ticket,name="buy_ticket"),
    path("my-tickets/", my_tickets, name="my_tickets"),
    path("winner/<int:lottery_id>/",winner_announcement,name="winner_announcement"),

]