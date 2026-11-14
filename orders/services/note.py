# imports from project
from orders.constants import CARD_FEE_MULTIPLIER, PaymentType
from orders.models import Order
from orders.services import config
from orders.services.pricing import effective_total, round_money
from orders.services.time import format_time
from orders.services.webhook_payload import is_weedmaps_source


def _payment_line(order: Order) -> str:
    """The first part of a WebJoint order note: how the customer pays, with the card-fee total."""
    payment_type = order.payment_type
    debit_total = round_money(effective_total(order) * CARD_FEE_MULTIPLIER)

    if config.is_merchant_pay_order(order):
        first_line = "merchant pay"
    elif payment_type == PaymentType.CASH:
        first_line = "WM says cash" if is_weedmaps_source(order.source) else "cash"
        first_line += f"\nif TTP: ${debit_total}"
    else:
        first_line = f"TTP: ${debit_total}"
    return first_line


# builds order-notes text for WebJoint from an Order model instance.
# reads payment_type/total/eta directly off the order, so the caller is
# responsible for passing an order whose fields reflect the final, approved
# state (e.g. re-fetched from the DB after a dispatcher edits the ETA window).
def get_order_notes(order: Order) -> str:
    if order.eta_start and order.eta_end:
        eta_line = f"ETA: {format_time(order.eta_start)}-{format_time(order.eta_end)}"
    else:
        eta_line = "ETA: TBD"
    return _payment_line(order) + "\n" + eta_line


# the note for a 3rd St storefront order: how it is paid (cash, or TTP with the total), and no ETA,
# since the customer is standing in the store.
def get_storefront_order_notes(order: Order) -> str:
    return _payment_line(order)
