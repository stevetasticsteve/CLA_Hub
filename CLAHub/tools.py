import logging
import os
import sys
from io import BytesIO

from PIL import Image, ImageOps
from django.core.files.uploadedfile import InMemoryUploadedFile

from CLAHub import base_settings

logger = logging.getLogger("root")


def compress_picture(picture, compressed_size):
    try:
        im = Image.open(picture)
    except IOError:
        logger.error("An invalid image was submitted")
        return None
    logger.info(
        "Compressing picture, target size %sx%s"
        % (compressed_size[0], compressed_size[1])
    )
    # get correct orientation
    # PIL has an error, skip operation if error arises
    try:
        im = ImageOps.exif_transpose(im)
    except TypeError:
        logger.error("PIL error %s - image rotated manually" % str(picture))
        im = im.rotate(270, expand=True)
    except IndexError:
        logger.error(
            "PIL IndexError - {image} not rotated. May need to check it manually".format(
                image=str(picture)
            )
        )
        im = im.rotate(180, expand=True)

    output = BytesIO()
    im.thumbnail(compressed_size)
    im.save(output, format="JPEG", quality=90)
    output.seek(0)
    picture = InMemoryUploadedFile(
        output,
        "PictureField",
        "%s.jpg" % picture.name.split(".")[0],
        "image/jpeg",
        sys.getsizeof(output),
        None,
    )
    size = sys.getsizeof(output) / 1000000
    logger.info("Picture compressed to %s Mb\n" % size)
    return picture


def check_already_imported(picture):
    # look in CE uploads for files user has already uploaded

    # todo It's possible this could misbehave if a file has the same name and the user intends that
    # to upload it. An uncompressed image would go through. If it went into a different upload folder
    # it wouldn't clash with the name previously.

    imported_files = list_all_files(
        os.path.join(base_settings.MEDIA_ROOT, "CultureEventFiles")
    )

    if os.path.basename(str(picture)) in imported_files:
        logger.info("This file already exists: " + os.path.basename(str(picture)))
        return True


def list_all_files(path):
    # create a list of all file names recursively in a directory
    try:
        list_of_file = os.listdir(path)
    except FileNotFoundError:
        return []
    all_files = list()
    for entry in list_of_file:
        full_path = os.path.join(path, entry)
        if os.path.isdir(full_path):
            all_files = all_files + list_all_files(full_path)
        else:
            all_files.append(full_path)
    all_files = [os.path.basename(file) for file in all_files]

    return all_files
