
from django.db import migrations


def create_categories(apps, schema_editor):
    Category = apps.get_model("marketplace", "Category")

    categories = [
        ("Tomatoes", "tomatoes"),
        ("Potatoes", "potatoes"),
        ("Onions", "onions"),
        ("Maize", "maize"),
        ("Beans", "beans"),
        ("Avocados", "avocados"),
        ("Bananas", "bananas"),
        ("Cabbages", "cabbages"),
        ("Sukuma Wiki", "sukuma-wiki"),
        ("Carrots", "carrots"),
        ("Mangoes", "mangoes"),
        ("Capsicum", "capsicum"),
    ]

    for name, slug in categories:
        Category.objects.get_or_create(
            name=name,
            defaults={
                "slug": slug,
                "is_active": True,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("marketplace", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(
            create_categories,
            migrations.RunPython.noop,
        ),
    ]
