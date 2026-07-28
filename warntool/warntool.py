#!/usr/bin/env python3

import sys
import time
from pathlib import Path
from signal import SIG_DFL
from signal import SIGPIPE
from signal import signal

import hs
from asserttool import ic
from eprint import eprint
from mounttool import block_special_path_is_mounted
from pathtool import path_is_block_special

signal(SIGPIPE, SIG_DFL)


def warn(
    devices: tuple[Path, ...],
    *,
    symlink_ok: bool,
    full_disk: bool = False,
    msg: None | str = None,
    disk_size: None | str = None,
) -> None:
    assert isinstance(devices, tuple)
    disk_gib_set: set[str] = set()
    for device in devices:
        device = Path(device)
        assert path_is_block_special(device, symlink_ok=symlink_ok)
        assert not block_special_path_is_mounted(device.resolve())

        if msg:
            eprint(msg)
        else:
            eprint(
                "THIS WILL DESTROY ALL DATA ON",
                " ".join(Path(_).as_posix() for _ in devices),
                "_REMOVE_ ANY HARD DRIVES (and removable storage like USB sticks) WHICH YOU DO NOT WANT TO ACCIDENTLY DELETE THE DATA ON",
            )

        fdisk_output = str(hs.Command("fdisk")("--list", device.as_posix()))
        print(fdisk_output, file=sys.stderr)
        disk_gib = fdisk_output.split(f"Disk {device}: ")[1].split(" ")[0]
        float(disk_gib)
        disk_gib_set.add(disk_gib)
        if len(disk_gib_set) > 1:
            ic(disk_gib_set)
            raise ValueError("disks are not the same size!", sorted(disk_gib_set))
        print("", file=sys.stderr)

        if full_disk:
            continue

        if disk_size:
            answer = disk_size
        else:
            answer = input(
                "Do you want to delete all of your data? (type the size of the disk to proceed): "
            )
        if answer != disk_gib:
            ic(f"INCORRECT, the size in GiB is: {disk_gib}, not {answer}:")
            sys.exit(1)

    eprint("Sleeping 5 seconds, press CTRL-c to cancel")
    time.sleep(5)
