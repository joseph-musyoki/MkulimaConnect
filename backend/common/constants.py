"""Project-wide constants shared by several apps."""

# User roles (stored in accounts.User.role)
ROLE_FARMER = "farmer"
ROLE_BUYER = "buyer"
ROLE_TRANSPORTER = "transporter"
ROLE_ADMIN = "admin"

# Currency shown in messages. The system only deals in Kenyan shillings.
CURRENCY = "KSh"

# Default produce categories created on demand (e.g. by USSD listings).
DEFAULT_CATEGORIES = [
    ("Vegetables", "Fresh vegetables such as tomatoes, onions and kale."),
    ("Fruits", "Fresh fruits such as mangoes, bananas and avocados."),
    ("Cereals", "Maize, rice, wheat, sorghum and millet."),
    ("Legumes", "Beans, green grams, cowpeas and pigeon peas."),
    ("Other Produce", "Other selected agricultural products."),
]
