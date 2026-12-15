import json
from pathlib import Path
from typing import Any

import jsonschema
import pytest

MESSAGES_DIR = Path('messages')
ICON_PREFIX = 'https://raw.githubusercontent.com/rotki/data/main/messages/'

ACTION = {
    'type': 'object',
    'properties': {
        'text': {'type': 'string'},
        'url': {'type': 'string', 'pattern': '^https://'},
    },
    'required': ['text', 'url'],
    'additionalProperties': False,
}
PERIOD = {
    'type': 'object',
    'properties': {
        'start': {'type': 'integer', 'exclusiveMinimum': 0},
        'end': {'type': 'integer', 'exclusiveMinimum': 0},
    },
    'required': ['start', 'end'],
    'additionalProperties': False,
}
# The app silently ignores unknown keys, so reject them here
DASHBOARD_SCHEMA = {
    'type': 'array',
    'items': {
        'type': 'object',
        'properties': {
            'message': {'type': 'string'},
            'message_highlight': {'type': 'string'},
            'action': ACTION,
            'period': PERIOD,
            'target': {'enum': ['free', 'premium']},
        },
        'required': ['message', 'period'],
        'additionalProperties': False,
    },
}
WELCOME_SCHEMA = {
    'type': 'object',
    'properties': {
        'header': {'type': 'string'},
        'text': {'type': 'string'},
        'messages': {
            'type': 'array',
            'items': {
                'type': 'object',
                'properties': {
                    'header': {'type': 'string'},
                    'icon': {'type': 'string'},
                    'text': {'type': 'string'},
                    'action': ACTION,
                    'period': PERIOD,
                },
                'required': ['text', 'period'],
                'additionalProperties': False,
            },
        },
    },
    'required': ['messages'],
    'additionalProperties': False,
}


def load(name: str) -> Any:
    return json.loads((MESSAGES_DIR / name).read_text(encoding='utf-8'))


@pytest.mark.parametrize(('name', 'schema'), [
    ('dashboard.json', DASHBOARD_SCHEMA),
    ('welcome.json', WELCOME_SCHEMA),
])
def test_messages_schema(name: str, schema: dict[str, Any]) -> None:
    """Check that the messages only use fields that the app understands"""
    jsonschema.validate(load(name), schema)


def test_message_periods() -> None:
    """Check that every message ends after it starts"""
    for message in load('dashboard.json') + load('welcome.json')['messages']:
        assert message['period']['start'] < message['period']['end'], message


def test_welcome_icons() -> None:
    """Check that icons are SVG files of this repo, served from main"""
    for message in load('welcome.json')['messages']:
        if (icon := message.get('icon')) is None:
            continue
        assert icon.startswith(ICON_PREFIX) and icon.endswith('.svg'), icon
        assert (MESSAGES_DIR / icon.removeprefix(ICON_PREFIX)).is_file(), icon
