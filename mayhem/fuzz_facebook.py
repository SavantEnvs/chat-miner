#!/opt/toolchains/python/venv/bin/python3
"""Fuzz FacebookMessengerParser on a chat-export file (the whole input is the file)."""

import harness_util as h


def one_input(data):
    with h.temp_file(data, '.json') as path:
        try:
            parser = h.chatparsers.FacebookMessengerParser(path)
            parser.parse_file()
            parser.parsed_messages.get_df()
        except h.EXPECTED:
            return -1


if __name__ == '__main__':
    h.run(one_input)
