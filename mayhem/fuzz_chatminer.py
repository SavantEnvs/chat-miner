#!/opt/toolchains/python/venv/bin/python3
"""Fuzz every chat-miner parser from one target (the legacy fuzz-chatminer, ported to the current API).
First byte selects the parser (and the Telegram chat_name); the rest is the file."""

import harness_util as h

P = h.chatparsers


def one_input(data):
    if not data:
        return -1
    choice, body = data[0] % 7, data[1:]
    with h.temp_file(body, '.txt') as path:
        try:
            if choice == 0:
                parser = P.WhatsAppParser(path)
            elif choice == 1:
                parser = P.SignalParser(path)
            elif choice == 2:
                parser = P.TelegramJsonParser(path)
            elif choice == 3:
                parser = P.TelegramJsonParser(path, 'Chatname')
            elif choice == 4:
                parser = P.FacebookMessengerParser(path)
            elif choice == 5:
                parser = P.InstagramJsonParser(path)
            else:
                parser = P.WhatsAppParser(path)
            parser.parse_file()
            parser.parsed_messages.get_df()
        except h.EXPECTED:
            return -1


if __name__ == '__main__':
    h.run(one_input)
