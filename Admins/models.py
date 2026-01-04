from django.db import models
from django.contrib.auth.models import User

class LotteryRound(models.Model):
    STATUS_CHOICES = [
        ("UPCOMING", "Upcoming"),
        ("ACTIVE", "Active"),
        ("CLOSED", "Closed"),
    ]

    title = models.CharField(max_length=200)
    ticket_price = models.DecimalField(max_digits=10, decimal_places=4)
    max_tickets = models.PositiveIntegerField()
    
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="UPCOMING"
    )

    winner_ticket = models.OneToOneField(
        "LotteryTicket",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="won_lottery"
    )

    prize_distributed = models.BooleanField(default=False)

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="created_lotteries"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.status})"

class LotteryTicket(models.Model):
    lottery = models.ForeignKey(
        LotteryRound,
        on_delete=models.CASCADE,
        related_name="tickets"
    )
    token_id = models.PositiveIntegerField(unique=True)
    is_sold = models.BooleanField(default=False)
    owner = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )

    def __str__(self):
        return f"Token #{self.token_id} | {self.lottery.title}"
    
class AdminAuditLog(models.Model):
    ACTION_CHOICES = [
        ("CREATE_LOTTERY", "Create Lottery"),
        ("ACTIVATE_LOTTERY", "Activate Lottery"),
        ("CLOSE_LOTTERY", "Close Lottery"),
        ("MINT_TICKETS", "Mint Tickets"),
        ("SELECT_WINNER", "Select Winner"),
        ("DISTRIBUTE_PRIZE", "Distribute Prize"),
        ("DELETE_LOTTERY", "Delete Lottery"),
        ("USER_STATUS_CHANGE", "User Status Change"),
    ]

    admin = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True
    )
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} by {self.admin} at {self.timestamp}"

class AppSettings(models.Model):
    platform_fee_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00
    )

    max_tickets_per_user = models.PositiveIntegerField(default=10)

    lottery_enabled = models.BooleanField(default=True)

    randomness_mode = models.CharField(
        max_length=20,
        default="SYSTEM",  # SYSTEM | CHAINLINK (future)
    )

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "Global App Settings"

class SmartContractRecord(models.Model):
    name = models.CharField(max_length=100)
    contract_address = models.CharField(max_length=42)
    network = models.CharField(max_length=50, default="Ganache")
    abi_version = models.CharField(max_length=50, default="v1.0")
    deployed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True
    )
    deployed_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.contract_address})"
