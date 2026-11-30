
from django.db import migrations


def replace_categories(apps, schema_editor):
    Category = apps.get_model("marketplace", "Category")

    old_categories = [
        "Tomatoes",
        "Potatoes",
        "Onions",
        "Maize",
        "Beans",
        "Avocados",
        "Bananas",
        "Cabbages",
        "Sukuma Wiki",
        "Carrots",
        "Mangoes",
        "Capsicum",
    ]

    # Remove the original categories.
    Category.objects.filter(name__in=old_categories).delete()

    # Create the new broad marketplace categories.
    new_categories = [
        ("Vegetables", "vegetables"),
        ("Fruits", "fruits"),
        ("Cereals & Grains", "cereals-grains"),
        ("Legumes", "legumes"),
        ("Livestock", "livestock"),
        ("Poultry", "poultry"),
        ("Dairy Products", "dairy-products"),
        ("Tubers & Roots", "tubers-roots"),
        ("Herbs & Spices", "herbs-spices"),
        ("Nuts & Seeds", "nuts-seeds"),
        ("Flowers & Ornamentals", "flowers-ornamentals"),
        ("Other Farm Products", "other-farm-products"),
    ]

    for name, slug in new_categories:
        Category.objects.get_or_create(
            name=name,
            defaults={
                "slug": slug,
                "is_active": True,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("marketplace", "0002_seed_initial_categories"),
    ]

    operations = [
        migrations.RunPython(
            replace_categories,
            migrations.RunPython.noop,
        ),
    ]
