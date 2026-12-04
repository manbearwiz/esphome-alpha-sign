"""Sign over a fake port: what actually goes down the wire."""

from alpha_sign import Sign, protocol as p


class FakePort:
    """Records writes; answers each write with `reply` (as a sign answers a read command)."""

    def __init__(self, reply=b""):
        self.written, self.reply, self.pending, self.closed = [], reply, b"", False

    def write(self, data):
        self.written.append(data)
        self.pending += self.reply

    def flush(self):
        pass

    def read(self, size):
        chunk, self.pending = self.pending[:size], self.pending[size:]
        return chunk

    def close(self):
        self.closed = True


def test_show_sends_one_packet():
    port = FakePort()
    with Sign(port, gap=0) as sign:
        sign.show("GOOD|MORNING", mode="hold", color="green")
    assert port.written == [p.packet(b"AA\x1b b\x1c2GOOD\x0cMORNING")]
    assert port.closed


def test_query_returns_parsed_reply():
    body = p.STX + b"E!00" + p.ETX
    reply = p.SOH + b"000" + body + f"{sum(body):04X}".encode() + p.EOT
    replies, raw = Sign(FakePort(reply), gap=0).query(p.read_special("!"), wait=0.5)
    assert replies == [(b"E!00", True)]
