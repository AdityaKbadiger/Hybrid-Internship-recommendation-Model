import json
from datetime import datetime
from django.core.management.base import BaseCommand
from recommender_app.models import Internship

class Command(BaseCommand):
    help = 'Imports sample internship data from mongodb_internships.json'

    def handle(self, *args, **options):
        json_file_path = 'mongodb_internships.json'
        with open(json_file_path, 'r') as f:
            internships_data = json.load(f)

        for internship_dict in internships_data:
            # Convert date strings to datetime objects
            internship_dict['start_date'] = datetime.strptime(internship_dict['start_date'], '%Y-%m-%d').date()
            internship_dict['end_date'] = datetime.strptime(internship_dict['end_date'], '%Y-%m-%d').date()
            internship_dict['posted_date'] = datetime.strptime(internship_dict['posted_date'], '%Y-%m-%d').date()
            
            Internship.objects.create(**internship_dict)
            self.stdout.write(self.style.SUCCESS(f"Successfully imported internship: {internship_dict['title']}"))

        self.stdout.write(self.style.SUCCESS('Finished importing all sample internships.'))

