import os

from cloudinary_storage.storage import MediaCloudinaryStorage
from django.core.files.storage import FileSystemStorage


class VideoCloudinaryStorage(MediaCloudinaryStorage):
    RESOURCE_TYPE = 'video'


def get_video_storage():
    if os.environ.get('CLOUDINARY_CLOUD_NAME'):
        return VideoCloudinaryStorage()
    return FileSystemStorage()

