import pytest

from ledger_rig.__main__ import main
from ledger_rig.bridge import Bridge

ARGV = ["bridge", "--apdu", "127.0.0.1:9999", "--serial", "0001"]


@pytest.mark.parametrize(
    ("model", "pid", "name"),
    [
        ("nanosp", 0x5011, "Ledger Nano S Plus"),
        ("nanox", 0x4011, "Ledger Nano X"),
        ("stax", 0x6011, "Ledger Stax"),
        ("flex", 0x7011, "Ledger Flex"),
    ],
)
def test_model_sets_pid_and_name(model, pid, name):
    bridge = Bridge("127.0.0.1", 9999, "0001", model=model)
    assert (bridge.pid, bridge.name) == (pid, name)


@pytest.mark.parametrize(
    ("extra", "expected"),
    [
        ([], (0x5011, "Ledger Nano S Plus")),
        (["--model", "stax"], (0x6011, "Ledger Stax")),
    ],
)
def test_command_line_model(monkeypatch, extra, expected):
    ran = []
    monkeypatch.setattr(Bridge, "run", lambda self: ran.append((self.pid, self.name)))
    main([*ARGV, *extra])
    assert ran == [expected]


def test_command_line_refuses_unknown_model():
    with pytest.raises(SystemExit) as refused:
        main([*ARGV, "--model", "nanos"])
    assert refused.value.code == 2
