import datetime
import re
import time

import bleach
import markdown
from django.contrib.auth.decorators import login_required

import CLAHub.base_settings


def conditional_login(func):
    if CLAHub.base_settings.LOGIN_EVERYWHERE:
        return login_required(func)
    else:
        return func


def set_text_tags_attributes():
    """Set which html tags and attributes are allowable for showing in
    texts."""
    allowed_attributes = {
        tag: list(attrs)
        for tag, attrs in bleach.sanitizer.ALLOWED_ATTRIBUTES.items()
    }

    #: Set of allowed tags
    allowed_tags = frozenset(
        (
            "a",
            "abbr",
            "acronym",
            "b",
            "blockquote",
            "code",
            "em",
            "i",
            "li",
            "ol",
            "strong",
            "ul",
        )
    )

    allowed_attributes["a"].append("onclick")
    return allowed_attributes, allowed_tags


def hyperlink_timestamps(id, text):
    """Add auto links for text timestamps, needs the text and the text object
    id."""
    time_stamp_re = re.compile(r"\d:\d\d:\d\d(?!<)")
    while re.search(time_stamp_re, text):
        match = re.search(time_stamp_re, text)
        timestamp = match.group()
        d = time.strptime(timestamp, "%H:%M:%S")
        seconds = datetime.timedelta(
            hours=d.tm_hour, minutes=d.tm_min, seconds=d.tm_sec
        ).total_seconds()
        text = text.replace(
            timestamp,
            f'<a href="#a" onClick="{{text_{id}_audio.currentTime={seconds}}};">{timestamp}</a>',
        )
    return text


def format_text_html(text_obj):
    """Apply markdown and timestamp links and return."""
    text = hyperlink_timestamps(text_obj.id, text_obj.orthographic_text)

    allowed_attributes, allowed_tags = set_text_tags_attributes()
    return markdown.markdown(
        bleach.clean(text, tags=allowed_tags, attributes=allowed_attributes)
    )
