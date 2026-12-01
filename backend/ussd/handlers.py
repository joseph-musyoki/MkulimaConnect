"""
Menu logic (a small state machine). Each handler receives the session, the farmer
(or None) and the latest user input, and returns a USSDReply.
Entering "0" anywhere returns to the main menu.
"""
from . import services, sessions
from .gateway import con, end
from .validators import clean_name, parse_positive_decimal

MAIN_MENU = ("Welcome to MkulimaConnect\n1. List Produce\n2. My Orders\n3. Accept Order\n"
             "4. Prepare Order\n5. Mark Ready for Pickup\n6. Delivery Status\n7. Payment Status\n0. Exit")
UNREGISTERED_MENU = "Welcome to MkulimaConnect\n1. Register as farmer\n2. Exit"
INVALID = "Invalid choice. "


def show_main(session, farmer):
    sessions.reset(session)
    return con(MAIN_MENU) if farmer else con(UNREGISTERED_MENU)


def start(session, farmer):
    return show_main(session, farmer)


# ------------------------------ main menu ---------------------------------
def main_menu(session, farmer, text):
    if not farmer:
        if text == "1":
            sessions.set_state(session, "REG_NAME")
            return con("Registration\nEnter your full name:")
        return end("Thank you for using MkulimaConnect.")
    if text == "1":
        sessions.set_state(session, "LIST_SELECT")
        return con("Select produce\n1. Tomatoes\n2. Potatoes\n3. Onions\n4. Other\n0. Back")
    if text == "2":
        orders = services.recent_orders(farmer)
        body = "\n".join(f"{o.reference[-6:]} {o.get_status_display()} KSh{o.total_amount:.0f}" for o in orders)
        return end(f"Recent orders\n{body}" if orders else "You have no orders yet.")
    if text == "3":
        orders = services.pending_orders(farmer)
        if not orders:
            return end("You have no pending orders.")
        sessions.set_state(session, "ACCEPT_SELECT", order_ids=[o.pk for o in orders])
        lines = "\n".join(f"{i}. {o.reference[-6:]} KSh{o.total_amount:.0f}" for i, o in enumerate(orders, 1))
        return con(f"Pending orders\n{lines}\n0. Back")
    if text == "4":
        orders = services.orders_to_prepare(farmer)
        if not orders:
            return end("You have no paid orders to prepare.")
        sessions.set_state(session, "PREPARE_SELECT", order_ids=[o.pk for o in orders])
        lines = "\n".join(f"{i}. {o.reference[-6:]} KSh{o.total_amount:.0f}" for i, o in enumerate(orders, 1))
        return con(f"Orders to prepare\n{lines}\n0. Back")
    if text == "5":
        orders = services.orders_to_mark_ready(farmer)
        if not orders:
            return end("You have no orders being prepared.")
        sessions.set_state(session, "READY_SELECT", order_ids=[o.pk for o in orders])
        lines = "\n".join(f"{i}. {o.reference[-6:]} KSh{o.total_amount:.0f}" for i, o in enumerate(orders, 1))
        return con(f"Orders being prepared\n{lines}\n0. Back")
    if text == "6":
        ds = services.recent_deliveries(farmer)
        body = "\n".join(f"{d.order.reference[-6:]}: {d.get_status_display()}" for d in ds)
        return end(f"Deliveries\n{body}" if ds else "No deliveries yet.")
    if text == "7":
        lines = services.payment_lines(farmer)
        body = "\n".join(f"{ref[-6:]}: {st}" for ref, st in lines)
        return end(f"Payments\n{body}" if lines else "No payments yet.")
    if text == "0":
        sessions.terminate(session)
        return end("Thank you for using MkulimaConnect.")
    return con(INVALID + MAIN_MENU)


# ----------------------------- registration -------------------------------
def reg_name(session, farmer, text):
    name = clean_name(text)
    if not name:
        return con("Invalid name. Enter your full name:")
    sessions.set_state(session, "REG_COUNTY", full_name=name)
    return con("Enter your county:")


def reg_county(session, farmer, text):
    county = clean_name(text)
    if not county:
        return con("Invalid county. Enter your county:")
    sessions.set_state(session, "REG_LOCATION", county=county)
    return con("Enter your village / farm location:")


def reg_location(session, farmer, text):
    loc = clean_name(text, max_len=100)
    if not loc:
        return con("Invalid location. Enter your location:")
    sessions.set_state(session, "REG_CONFIRM", location=loc)
    d = session.data
    return con(f"Confirm\n{d['full_name']}\n{d['county']}, {loc}\n1. Confirm\n0. Cancel")


def reg_confirm(session, farmer, text):
    if text != "1":
        return con(INVALID + "1. Confirm\n0. Cancel")
    d = session.data
    services.register_farmer(session.phone_number, d["full_name"], d["county"], d["location"])
    sessions.terminate(session)
    return end("Registration successful! Dial again to list your produce.")


# ------------------------------ list produce ------------------------------
def list_select(session, farmer, text):
    if text in services.QUICK_PRODUCE:
        name, cat = services.QUICK_PRODUCE[text]
        sessions.set_state(session, "LIST_QTY", produce=name, category=cat)
        return con(f"{name}\nEnter quantity available (kg):")
    if text == "4":
        sessions.set_state(session, "LIST_NAME")
        return con("Enter produce name:")
    return con(INVALID + "1. Tomatoes\n2. Potatoes\n3. Onions\n4. Other\n0. Back")


def list_name(session, farmer, text):
    name = clean_name(text, max_len=50)
    if not name:
        return con("Invalid name. Enter produce name:")
    sessions.set_state(session, "LIST_QTY", produce=name, category="Other Produce")
    return con(f"{name}\nEnter quantity available (kg):")


def list_qty(session, farmer, text):
    qty = parse_positive_decimal(text)
    if qty is None:
        return con("Invalid quantity. Enter a number, e.g. 500:")
    sessions.set_state(session, "LIST_PRICE", quantity=str(qty))
    return con("Enter price per kg (KSh):")


def list_price(session, farmer, text):
    price = parse_positive_decimal(text)
    if price is None:
        return con("Invalid price. Enter a number, e.g. 45:")
    sessions.set_state(session, "LIST_CONFIRM", price=str(price))
    d = session.data
    return con(f"Confirm listing\n{d['produce']} {d['quantity']}kg @ KSh{price}/kg\n1. Confirm\n0. Cancel")


def list_confirm(session, farmer, text):
    if text != "1":
        return con(INVALID + "1. Confirm\n0. Cancel")
    from decimal import Decimal

    d = session.data
    services.create_listing(farmer, d["produce"], d["category"], Decimal(d["quantity"]), Decimal(d["price"]))
    sessions.terminate(session)
    return end(f"Your {d['produce']} listing is live. Buyers can now order.")


# ------------------------------ accept order ------------------------------
def accept_select(session, farmer, text):
    ids = session.data.get("order_ids", [])
    if not text.isdigit() or not 1 <= int(text) <= len(ids):
        return con(INVALID + "Choose a number from the list or 0 to go back.")
    sessions.set_state(session, "ACCEPT_CONFIRM", order_id=ids[int(text) - 1])
    return con("Accept this order?\n1. Yes, accept\n0. Cancel")


def accept_confirm(session, farmer, text):
    if text != "1":
        return con(INVALID + "1. Yes, accept\n0. Cancel")
    try:
        order = services.accept_order(farmer, session.data["order_id"])
    except Exception as exc:  # business-rule errors are shown in plain language
        sessions.terminate(session)
        return end(f"Could not accept: {getattr(exc, 'detail', exc)}"[:150])
    sessions.terminate(session)
    return end(f"Order {order.reference[-6:]} accepted. The buyer will now pay.")


def _select_workflow_order(session, text, state, prompt):
    ids = session.data.get("order_ids", [])
    if not text.isdigit() or not 1 <= int(text) <= len(ids):
        return con(INVALID + "Choose a number from the list or 0 to go back.")
    sessions.set_state(session, state, order_id=ids[int(text) - 1])
    return con(prompt)


def prepare_select(session, farmer, text):
    return _select_workflow_order(session, text, "PREPARE_CONFIRM", "Start preparing this order?\n1. Yes\n0. Cancel")


def prepare_confirm(session, farmer, text):
    if text != "1":
        return con(INVALID + "1. Yes\n0. Cancel")
    try:
        order = services.prepare_order(farmer, session.data["order_id"])
    except Exception as exc:
        sessions.terminate(session)
        return end(f"Could not prepare order: {getattr(exc, 'detail', exc)}"[:150])
    sessions.terminate(session)
    return end(f"Order {order.reference[-6:]} is being prepared.")


def ready_select(session, farmer, text):
    return _select_workflow_order(session, text, "READY_CONFIRM", "Mark this order ready for pickup?\n1. Yes\n0. Cancel")


def ready_confirm(session, farmer, text):
    if text != "1":
        return con(INVALID + "1. Yes\n0. Cancel")
    try:
        order = services.mark_ready_for_pickup(farmer, session.data["order_id"])
    except Exception as exc:
        sessions.terminate(session)
        return end(f"Could not mark ready: {getattr(exc, 'detail', exc)}"[:150])
    sessions.terminate(session)
    return end(f"Order {order.reference[-6:]} is ready for pickup.")


STATE_HANDLERS = {
    "MAIN_MENU": main_menu, "REG_NAME": reg_name, "REG_COUNTY": reg_county, "REG_LOCATION": reg_location,
    "REG_CONFIRM": reg_confirm, "LIST_SELECT": list_select, "LIST_NAME": list_name, "LIST_QTY": list_qty,
    "LIST_PRICE": list_price, "LIST_CONFIRM": list_confirm, "ACCEPT_SELECT": accept_select,
    "ACCEPT_CONFIRM": accept_confirm,
    "PREPARE_SELECT": prepare_select, "PREPARE_CONFIRM": prepare_confirm,
    "READY_SELECT": ready_select, "READY_CONFIRM": ready_confirm,
}


def handle_request(req):
    """Entry point used by the view."""
    session, is_new = sessions.get_or_start(req)
    farmer = services.find_farmer(req.phone_number)
    if is_new or not req.text:
        return start(session, farmer)
    text = req.latest_input
    if text == "0" and session.state != "MAIN_MENU":
        return show_main(session, farmer)
    handler = STATE_HANDLERS.get(session.state)
    if handler is None:
        return show_main(session, farmer)
    return handler(session, farmer, text)
