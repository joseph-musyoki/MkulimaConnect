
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

    # Delete the original categories created in migration 0002.
    Category.objects.filter(name__in=old_categories).delete()

    new_categories = [
        "Vegetables",
        "Fruits",
        "Cereals & Grains",
        "Legumes",
        "Livestock",
        "Poultry",
        "Dairy Products",
        "Tubers & Roots",
        "Herbs & Spices",
        "Nuts & Seeds",
        "Flowers & Ornamentals",
        "Other Farm Products",
    ]

    for name in new_categories:
        Category.objects.get_or_create(
            name=name,
            defaults={"is_active": True},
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
