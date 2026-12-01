"""
Order state machine: the ONLY place that decides which status changes are legal.

    pending -> accepted -> awaiting_payment -> paid -> processing -> ready_for_pickup -> dispatched
            -> delivered -> completed
    pending -> rejected
    (pending | accepted | awaiting_payment) -> cancelled   (buyer / farmer / admin)
    (paid | processing | ready_for_pickup) -> cancelled    (admin only - refund review)
"""
from common.constants import ROLE_ADMIN, ROLE_BUYER, ROLE_FARMER
from common.exceptions import BusinessRuleError

from .models import Order

S = Order.Status

ALLOWED_TRANSITIONS = {
    S.PENDING: {S.ACCEPTED, S.REJECTED, S.CANCELLED},
    S.ACCEPTED: {S.AWAITING_PAYMENT, S.CANCELLED},
    S.AWAITING_PAYMENT: {S.PAID, S.CANCELLED},
    S.PAID: {S.PROCESSING, S.CANCELLED},
    S.PROCESSING: {S.READY_FOR_PICKUP, S.CANCELLED},
    S.READY_FOR_PICKUP: {S.DISPATCHED, S.CANCELLED},
    S.DISPATCHED: {S.DELIVERED},
    S.DELIVERED: {S.COMPLETED},
    S.REJECTED: set(),
    S.COMPLETED: set(),
    S.CANCELLED: set(),
}

# Who may cancel from which status
CANCELLABLE_BY = {
    ROLE_BUYER: {S.PENDING, S.ACCEPTED, S.AWAITING_PAYMENT},
    ROLE_FARMER: {S.ACCEPTED, S.AWAITING_PAYMENT},
    ROLE_ADMIN: {S.PENDING, S.ACCEPTED, S.AWAITING_PAYMENT, S.PAID, S.PROCESSING, S.READY_FOR_PICKUP},
}


def can_transition(current, new) -> bool:
    return new in ALLOWED_TRANSITIONS.get(current, set())


def assert_transition(current, new) -> None:
    if not can_transition(current, new):
        raise BusinessRuleError(f"An order that is '{current}' cannot change to '{new}'.")


def can_cancel(status, role) -> bool:
    return status in CANCELLABLE_BY.get(role, set())
