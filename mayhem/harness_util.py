"""Shared helpers for the chat-miner Atheris harnesses (imported by each mayhem/fuzz_*.py)."""

import logging
import os
import sys
import tempfile
from contextlib import contextmanager

# The harness runs from the checkout (PATCH re-runs build.sh after edits), so import the source tree.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ['TQDM_DISABLE'] = '1'  # progress bars only slow the fuzzer down

import atheris  # noqa: E402

with atheris.instrument_imports(include=['chatminer']):
    from chatminer import chatparsers  # noqa: E402

logging.disable(logging.CRITICAL)  # constant for every input: parsers log, the log text is not the oracle

# What a parser raises for a file that is not a valid chat export: bad JSON/dates/encodings (ValueError covers
# JSONDecodeError, UnicodeDecodeError and dateutil's ParserError), a wrong schema (KeyError, TypeError,
# AttributeError, IndexError), timestamps past datetime's range (OverflowError, OSError).
# UnboundLocalError and everything else is NOT listed: those are real defects and must crash.
EXPECTED = (ValueError, KeyError, TypeError, AttributeError, IndexError, OverflowError, OSError)


@contextmanager
def temp_file(data, suffix):
    """data written to a fresh file in $TMPDIR, removed afterwards (no state kept between inputs)."""
    fd, path = tempfile.mkstemp(suffix=suffix)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
        yield path
    finally:
        os.unlink(path)


def run(one_input):
    atheris.Setup(sys.argv, one_input)
    atheris.Fuzz()
