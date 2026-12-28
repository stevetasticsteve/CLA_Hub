import os
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from people import models


class ImportProfilesTest(TestCase):
    def setUp(self):
        media_root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, media_root)
        settings_override = override_settings(MEDIA_ROOT=media_root)
        settings_override.enable()
        self.addCleanup(settings_override.disable)

        import_folder = os.path.join(media_root, 'import')
        os.makedirs(import_folder)
        Image.new('RGB', (10, 10)).save(os.path.join(import_folder, 'steve.jpg'))

        self.client.force_login(User.objects.create_user(username='Tester'))
        # a village that was never one of the original hardcoded choices
        self.village = models.Village.objects.create(village_name='Newtown')

    def import_csv(self, content):
        return self.client.post(reverse('import_profiles'), {
            'file': SimpleUploadedFile('profiles.csv', content.encode('utf-8'))
        })

    def test_import_uses_villages_from_database(self):
        response = self.import_csv('steve.jpg,Newtown,Steve\n')

        self.assertRedirects(response, reverse('home'), fetch_redirect_response=False)
        person = models.Person.objects.get(name='Steve')
        self.assertEqual(person.village, self.village)
        self.assertTrue(person.picture.storage.exists(person.picture.name))
        self.assertTrue(person.thumbnail.storage.exists(person.thumbnail.name))

    def test_unknown_village_cancels_whole_import(self):
        response = self.import_csv('steve.jpg,Newtown,Steve\nsteve.jpg,Nowhere,Gerdine\n')

        self.assertContains(response, 'a village name has been spelt incorrectly')
        self.assertEqual(models.Person.objects.count(), 0)

    def test_missing_picture_cancels_import(self):
        response = self.import_csv('absent.jpg,Newtown,Steve\n')

        self.assertContains(response, 'not found in imports folder')
        self.assertEqual(models.Person.objects.count(), 0)
