#!/opt/toolchains/python/venv/bin/python3
"""Fuzz TelegramJsonParser. First byte: chat_name None (single export) or "Chatname" (batch export); the rest is the file."""

import harness_util as h


def one_input(data):
    if not data:
        return -1
    chat_name = None if data[0] % 2 == 0 else 'Chatname'
    with h.temp_file(data[1:], '.json') as path:
        try:
            parser = h.chatparsers.TelegramJsonParser(path, chat_name)
            parser.parse_file()
            parser.parsed_messages.get_df()
        except h.EXPECTED:
            return -1


if __name__ == '__main__':
    h.run(one_input)
