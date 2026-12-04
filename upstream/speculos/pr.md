Some code cannot be pointed at Speculos over TCP: hidapi clients, and solana-keychain's Rust tests, open a Ledger as a `/dev/hidraw*` device.

This adds `tools/uhid-bridge.py`, which connects to the APDU port and creates a USB HID Ledger device through Linux `/dev/uhid`, framed with `speculos.mcu.transport.usb`. Its vendor is `2c97` and its product ID follows `--model` (`nanosp` by default, `nanox`, `stax` or `flex`). It logs each APDU and reply, and exits when the APDU socket closes.

It is a script beside `tools/ledger-live-http-proxy.py` rather than a Speculos option because, like the proxy, it is a client of the APDU port. It needs Linux, root and `/dev/uhid`, which `speculos.py` does not, and it changes nothing under `speculos/`.

## Files

- `tools/uhid-bridge.py`: the bridge
- `tests/test_uhid_bridge.py`: framing, command line and uhid round trips
- `docs/user/clients.md`: a section after `## ledger-live-common`
- `CHANGELOG.md`: an `## [Unreleased]` entry above `## [0.27.7]`

## Tests

The uhid cases skip without root and `/dev/uhid`. To run them:

```shell
sudo modprobe uhid
sudo env PYTHONPATH=. "$(which python)" -m pytest -rs tests/test_uhid_bridge.py
```

Contributed under the repository's licence.
