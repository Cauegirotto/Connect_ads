"""
messaging/views.py
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from proposals.models import Proposal
from .forms import MessageForm
from .models import Conversation, Message


def _get_or_create_conversation(proposal):
    conv, _ = Conversation.objects.get_or_create(
        proposal=proposal,
        defaults={
            "company_user": proposal.campaign.company.user,
            "promoter_user": proposal.promoter.user,
        },
    )
    return conv


@login_required
def conversation(request, proposal_pk):
    proposal = get_object_or_404(Proposal, pk=proposal_pk)
    user = request.user

    # Permission check
    is_company = user.is_company and proposal.campaign.company.user == user
    is_promoter = user.is_promoter and proposal.promoter.user == user
    if not (is_company or is_promoter or user.is_admin_user):
        raise PermissionDenied

    conv = _get_or_create_conversation(proposal)

    if request.method == "POST":
        form = MessageForm(request.POST, request.FILES)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.conversation = conv
            msg.sender = user
            msg.save()

            # Notify the other party
            from payments.services import NotificationService
            other = conv.promoter_user if is_company else conv.company_user
            NotificationService.send(
                recipient=other,
                notification_type="new_message",
                title="Nova mensagem",
                message=f"{user.full_name} enviou uma mensagem sobre '{proposal.campaign.name}'.",
                url=f"/mensagens/proposta/{proposal_pk}/",
            )
            return redirect("messaging:conversation", proposal_pk=proposal_pk)
    else:
        form = MessageForm()
        # Mark unread messages as read
        Message.objects.filter(conversation=conv, is_read=False).exclude(
            sender=user
        ).update(is_read=True)

    return render(request, "messaging/conversation.html", {
        "conv": conv,
        "form": form,
        "proposal": proposal,
    })


@login_required
def inbox(request):
    user = request.user
    if user.is_company:
        conversations = Conversation.objects.filter(company_user=user)
    elif user.is_promoter:
        conversations = Conversation.objects.filter(promoter_user=user)
    else:
        conversations = Conversation.objects.all()
    return render(request, "messaging/inbox.html", {"conversations": conversations})
