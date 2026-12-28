import logging

from django.core.management.base import BaseCommand

from CE.models import CultureEvent

logger = logging.getLogger('root')


class Command(BaseCommand):
    help = '''If a CE\'s name is changed that change won't be reflected in the any automatic hyperlinks added to the
    description field. The solution is to schedule CLAHub to trigger the save function for all events periodically.
    Trigger via crontab using: source venv/bin/activate && python manage.py update_CEs'''

    def handle(self, **options):
        """Updates all culture events by running save() to refresh automatic hyperlinks."""
        for event in CultureEvent.objects.all():
            event.save()
        self.stdout.write(self.style.SUCCESS('All Culture events updated'))
        logger.info('All Culture events updated via management command')
