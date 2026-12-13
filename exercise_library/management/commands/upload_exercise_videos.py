import json
from pathlib import Path

import cloudinary
import cloudinary.uploader
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify

from exercise_library.models import Exercise


class Command(BaseCommand):
    help = 'Uploads local exercise videos to Cloudinary and writes a path mapping.'

    def handle(self, *args, **options):
        if not all([
            settings.CLOUDINARY_STORAGE['CLOUD_NAME'],
            settings.CLOUDINARY_STORAGE['API_KEY'],
            settings.CLOUDINARY_STORAGE['API_SECRET'],
        ]):
            raise CommandError(
                'Set CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, and '
                'CLOUDINARY_API_SECRET before uploading videos.'
            )

        media_root = Path(settings.MEDIA_ROOT)
        video_files = sorted(media_root.glob('*'))
        video_files = [path for path in video_files if path.is_file()]

        if not video_files:
            raise CommandError(f'No media files found in {media_root}.')

        cloudinary.config(
            cloud_name=settings.CLOUDINARY_STORAGE['CLOUD_NAME'],
            api_key=settings.CLOUDINARY_STORAGE['API_KEY'],
            api_secret=settings.CLOUDINARY_STORAGE['API_SECRET'],
            secure=True,
        )

        exercises_by_filename = {
            Path(exercise.video_file.name).name: exercise
            for exercise in Exercise.objects.exclude(video_file='')
        }
        mapping = {}
        for video_file in video_files:
            public_id = slugify(video_file.stem)
            self.stdout.write(f'Uploading {video_file.name}...')
            result = cloudinary.uploader.upload(
                str(video_file),
                resource_type='video',
                public_id=public_id,
                overwrite=True,
            )
            exercise = exercises_by_filename.get(video_file.name)
            if exercise:
                mapping[exercise.name] = result['public_id']

        mapping_path = settings.BASE_DIR / 'exercise_video_mapping.json'
        mapping_path.write_text(
            json.dumps(mapping, indent=2, ensure_ascii=False),
            encoding='utf-8',
        )

        self.stdout.write(self.style.SUCCESS(
            f'Uploaded {len(video_files)} videos and mapped '
            f'{len(mapping)} exercises. Mapping saved to {mapping_path.name}.'
        ))
