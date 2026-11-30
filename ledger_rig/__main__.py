import argparse
import logging
import os

from ledger_rig import buttons, rig
from ledger_rig.bridge import MODELS, Bridge, control
from ledger_rig.hold import hold, node
from ledger_rig.seeds import SEEDS


def _address(value: str) -> tuple[str, int]:
    host, port = value.rsplit(":", 1)
    return host, int(port)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="ledger_rig")
    commands = parser.add_subparsers(dest="command", required=True)
    bridge = commands.add_parser("bridge")
    bridge.add_argument("--apdu", type=_address, required=True)
    bridge.add_argument("--serial", required=True)
    bridge.add_argument("--locked", action="store_true")
    bridge.add_argument("--dashboard", action="store_true")
    bridge.add_argument("--model", choices=MODELS, default="nanosp")
    up = commands.add_parser("up")
    up.add_argument("--count", type=int, required=True)
    up.add_argument("--app", required=True)
    up.add_argument("--seeds", nargs="+")
    up.add_argument("--locked", action="store_true")
    up.add_argument("--dashboard", action="store_true")
    commands.add_parser("down")
    for command in ("lock", "unlock"):
        commands.add_parser(command).add_argument("serial")
    press = commands.add_parser("press")
    press.add_argument("serial")
    press.add_argument("button", choices=["left", "right", "both"])
    commands.add_parser("approve").add_argument("serial")
    commands.add_parser("reject").add_argument("serial")
    holding = commands.add_parser("hold")
    holding.add_argument("serial")
    holding.add_argument("--every", type=float, default=2)
    args = parser.parse_args(argv)
    if args.command == "up":
        seeds = args.seeds or SEEDS[: args.count]
        if len(seeds) != args.count:
            parser.error(f"--count {args.count} needs {args.count} seeds")
        devices = rig.up(args.app, seeds, args.locked, args.dashboard)
        for path, serial, port, api in devices:
            print(f"{path} {serial} {port} {api}")
        return
    if args.command == "down":
        rig.down()
        return
    if args.command in ("lock", "unlock"):
        try:
            control(args.serial, args.command)
        except OSError:
            parser.error(f"no bridge {args.serial}")
        return
    if args.command in ("press", "approve", "reject"):
        try:
            api = buttons.port(args.serial)
        except LookupError:
            parser.error(f"no device {args.serial}: run up first")
        if args.command == "press":
            buttons.press(api, args.button)
        elif args.command == "approve":
            buttons.walk(api, buttons.APPROVE)
        else:
            buttons.walk(api, buttons.REJECT)
        return
    if args.command == "hold":
        path = node(args.serial)
        if path is None:
            parser.error(f"no hidraw node for serial {args.serial}")
        fd = os.open(path, os.O_RDWR)
        try:
            hold(fd, args.every)
        except KeyboardInterrupt:
            pass
        finally:
            os.close(fd)
        return
    host, port = args.apdu
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    Bridge(
        host,
        port,
        args.serial,
        model=args.model,
        locked=args.locked,
        dashboard=args.dashboard,
    ).run()


if __name__ == "__main__":
    main()
