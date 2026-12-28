# Message format for the wired bus. Used by the Picos and the controller Pi.
# See shared/README.md for a description.
from binascii import crc32

REQUEST = ">"  # controller to Pico
REPLY = "<"    # Pico to controller
MAX_LENGTH = 200


def checksum(text):
    return "%04X" % (crc32(text.encode()) & 0xFFFF)


def encode(kind, address, words):
    body = "%s%02d %s" % (kind, address, " ".join(words))
    return (body + "*" + checksum(body) + "\n").encode()


def decode(kind, line):
    # Returns (address, words), or None if the line is damaged or not for us
    try:
        text = line.decode().strip()
        body, check = text.rsplit("*", 1)
        if not body.startswith(kind) or check != checksum(body):
            return None
        words = body[1:].split()
        return int(words[0]), words[1:]
    except (ValueError, IndexError):
        # Noise on the wire (a UnicodeError is also a ValueError)
        return None
