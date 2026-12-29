#!/opt/toolchains/python/venv/bin/python3
"""Fuzz ParsedMessageCollection.read_from_json (saved collections), then get_df and a write/read round trip."""

import os

import harness_util as h

P = h.chatparsers


def one_input(data):
    with h.temp_file(data, '.json') as path:
        coll = P.ParsedMessageCollection()
        try:
            coll.read_from_json(path)
        except h.EXPECTED:
            return -1
        try:
            coll.get_df()
        except (*h.EXPECTED, P.pl.exceptions.PolarsError):
            pass
        out = path + '.out'
        try:
            coll.write_to_json(out)
            again = P.ParsedMessageCollection()
            again.read_from_json(out)
        finally:
            if os.path.exists(out):
                os.unlink(out)
        assert again == coll, 'write_to_json/read_from_json round trip changed the collection'


if __name__ == '__main__':
    h.run(one_input)
