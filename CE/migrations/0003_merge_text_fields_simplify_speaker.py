import html
import re

from django.db import migrations

TAG_RE = re.compile(r"<[^>]+>")
WHITESPACE_RE = re.compile(r"\s+")


def merge_text_fields_and_clean_speaker(apps, schema_editor):
    Text = apps.get_model("CE", "Text")
    for text in Text.objects.all():
        updated_fields = []

        if text.phonetic_text:
            if text.transcription:
                text.transcription = f"{text.transcription}\n\n{text.phonetic_text}"
            else:
                text.transcription = text.phonetic_text
            updated_fields.append("transcription")

        raw_speaker = text.speaker or text.speaker_plain_text
        if raw_speaker:
            cleaned_speaker = raw_speaker
            if "<" in cleaned_speaker:
                cleaned_speaker = TAG_RE.sub("", cleaned_speaker)
                cleaned_speaker = html.unescape(cleaned_speaker)
            cleaned_speaker = WHITESPACE_RE.sub(" ", cleaned_speaker).strip()
            if cleaned_speaker != text.speaker:
                text.speaker = cleaned_speaker
                updated_fields.append("speaker")

        if updated_fields:
            text.save(update_fields=updated_fields)


class Migration(migrations.Migration):

    dependencies = [
        ("CE", "0002_example_CE_data"),
    ]

    operations = [
        migrations.RenameField(
            model_name="text",
            old_name="orthographic_text",
            new_name="transcription",
        ),
        migrations.RunPython(
            merge_text_fields_and_clean_speaker,
            reverse_code=migrations.RunPython.noop,
        ),
        migrations.RemoveField(
            model_name="text",
            name="phonetic_text",
        ),
        migrations.RemoveField(
            model_name="text",
            name="speaker_plain_text",
        ),
    ]
