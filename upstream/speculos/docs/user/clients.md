## uhid-bridge (hidapi)

On Linux, `tools/uhid-bridge.py` runs as root and creates a `/dev/hidraw*` node through `/dev/uhid`, with Ledger vendor `2c97` and the product ID of `--model` (`nanosp` by default, `nanox`, `stax` or `flex`). It logs one line per APDU and per reply, and exits when the APDU socket closes:

```shell
sudo modprobe uhid
sudo env PYTHONPATH=. ./tools/uhid-bridge.py --apdu 127.0.0.1:9999 --serial 0001
```
