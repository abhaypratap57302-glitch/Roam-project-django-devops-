from django.core.management.base import BaseCommand

from travel.models import Destination, Package


class Command(BaseCommand):
    help = "Add sample destinations and packages (only if the tables are empty)."

    def handle(self, *args, **options):
        if not Destination.objects.exists():
            Destination.objects.bulk_create([
                Destination(name="El Nido", region="Palawan", tagline="Beach paradise",
                            price_from=4999, rating=4.8, reviews=1200, theme="sea"),
                Destination(name="Baguio City", region="Benguet", tagline="Mountain getaway",
                            price_from=3200, rating=4.6, reviews=950, theme="mountain"),
                Destination(name="Siargao", region="Surigao del Norte", tagline="Surf and chill",
                            price_from=5500, rating=4.9, reviews=2000, theme="beach"),
                Destination(name="Vigan", region="Ilocos Sur", tagline="Heritage city",
                            price_from=4250, rating=4.7, reviews=780, theme="heritage"),
            ])
        if not Package.objects.exists():
            Package.objects.bulk_create([
                Package(title="Island Hopper Adventure", theme="sea",
                        blurb="Hop between Palawan beaches with boat tours, snorkeling and a sunset cruise."),
                Package(title="Northern Highland Escape", theme="mountain",
                        blurb="Cool mountain air, scenic viewpoints, food trips and local art in the north."),
            ])
        self.stdout.write(self.style.SUCCESS("Sample data ready."))
