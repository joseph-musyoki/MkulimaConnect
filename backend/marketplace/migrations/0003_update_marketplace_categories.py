
from django.db import migrations


def update_categories(apps, schema_editor):
    Category = apps.get_model("marketplace", "Category")

    # Preserve existing categories but deactivate them.
    Category.objects.all().update(is_active=False)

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
            defaults={
                "is_active": True,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("marketplace", "0002_seed_initial_categories"),
    ]

    operations = [
        migrations.RunPython(
            update_categories,
            migrations.RunPython.noop,
        ),
    ]
