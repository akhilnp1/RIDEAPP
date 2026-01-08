from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from accounts.permissions import IsAdmin
from .models import SupportTicket
from .serializers import SupportTicketSerializer


@api_view(["GET"])
@permission_classes([IsAdmin])
def admin_tickets(request):
    tickets = SupportTicket.objects.all().order_by("-id")
    serializer = SupportTicketSerializer(tickets, many=True)
    return Response(serializer.data)


@api_view(["POST"])
@permission_classes([IsAdmin])
def update_ticket_status(request):
    ticket_id = request.data.get("ticket_id")
    status = request.data.get("status")

    if not ticket_id or not status:
        return Response(
            {"error": "ticket_id and status required"},
            status=400
        )

    try:
        ticket = SupportTicket.objects.get(id=ticket_id)
    except SupportTicket.DoesNotExist:
        return Response({"error": "Ticket not found"}, status=404)

    ticket.status = status
    ticket.save()

    return Response({"message": "Ticket status updated"})
