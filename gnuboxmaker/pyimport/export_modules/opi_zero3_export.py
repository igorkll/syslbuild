from __main__ import *
import __main__
import consts

uboot_table = {
    "none": "linux-bootloaders/uboot/output/arm64/uboot_opi_zero3_default.bin",
    "fastest": "linux-bootloaders/uboot/output/arm64/uboot_opi_zero3_fast.bin",
    "no_uboot": "no_uboot"
}

def export_opi_zero3(builditems, cmdline, appendPartitions):
    dtboList_active = []
    for overlay in get_devicetree_overlays("opi_zero3"):
        dtboList_active.append(overlay + ".dtbo")

    devicetree = get_devicetree_override("opi_zero3")
    if devicetree:
        devicetree = devicetree + ".dtb"
    else:
        devicetree = "sun50i-h618-orangepi-zero3.dtb"

    items = [
        ["rootfs directory", "."],
        ["kernel_image/arm64/sunxi/kernel_modules", "/usr", RIGHTS_644_755],

        ["panfrost", "/etc/modules-load.d/panfrost.conf", RIGHTS_644, True],
        [get_gnuboxmaker_dirpath("services/reload_panfrost.service"), "/etc/systemd/system/reload_panfrost.service", RIGHTS_644],
    ]

    symlinks_after_items = [
        ["/etc/systemd/system/reload_panfrost.service", "/etc/systemd/system/multi-user.target.wants/reload_panfrost.service"]
    ]

    if __main__.current_project.integrate_armbian_firmwares_if_need:
        symlinks_after_items.append(["/etc/systemd/system/BT_AW859A.service", "/etc/systemd/system/multi-user.target.wants/BT_AW859A.service"])

        items.append(["blobs/hciattach_opi", "/usr/local/bin/hciattach_opi", RIGHTS_755])
        items.append(["uwe5622_bsp_sdio\nsprdwl_ng\nsprdbt_tty", "/etc/modules-load.d/uwe5622.conf", RIGHTS_644, True])
        items.append([get_gnuboxmaker_dirpath("services/BT_AW859A.service"), "/etc/systemd/system/BT_AW859A.service", RIGHTS_644])

        items.append(["armbian_firmware", "/usr/lib/firmware", RIGHTS_644_755])

    builditems.append({
        "architectures": ["arm64"],

        "type": "directory",
        "name": "rootfs directory OPI ZERO 3",
        "export": False,

        "items": items,
        "symlinks_after_items": symlinks_after_items,
        "delete": consts.delete_uefi_arm64_for_other_arm
    })

    builditems.append({
        "architectures": ["arm64"],

        "type": "filesystem",
        "name": "rootfs_opi_zero3.img",
        "export": False,

        "source": "rootfs directory OPI ZERO 3",

        "fs_type": "ext4",
        "size": __main__.current_project.size_root_partition, 
        "minsize": __main__.current_project.minsize_root_partition,
        "label": "rootfs"
    })

    setup_export_initramfs(builditems, "opi_zero3")

    boot_part_items = [
        ["kernel_image/arm64/sunxi/dtbs", "/dtbs"]
    ]

    """
    uboot_preset = get_uboot_preset_path("opi_zero3", __main__.current_project.uboot_preset)
    if uboot_preset:
        boot_part_items.append([uboot_preset, "/uboot.env"])
    """

    builditems.append({
        "architectures": ["arm64"],

        "type": "singleboard",
        "name": f"{__main__.current_project_name} OPI ZERO 3.img",
        "export": True,

        "singleboardType": "uboot-offset",

        "extlinux_path": "start.conf",
        "uboot_script": get_gnuboxmaker_dirpath("uboot_bootscript.cmd"),

        # "bootloader": "blobs/u-boot-sunxi-with-spl.bin",
        "bootloader": get_uboot_path(uboot_table[__main__.current_project.uboot_preset]),
        "no_bootloader": __main__.current_project.uboot_preset == "no_uboot",
        "bootloader_offset": 16,
        "bootloaderDtb": devicetree,

        "dtbList": devicetree_get_files("opi_zero3", "dtb"),
        "dtboList": devicetree_get_files("opi_zero3", "dtbo"),
        "dtboList_active": dtboList_active,

        "boot_part_items": boot_part_items,
        "trigger_boot_flag": "opi_zero3",

        "kernel": "kernel_image/arm64/sunxi/kernel.img",
        "initramfs": "initramfs_opi_zero3.img",
        "rootfs": "rootfs_opi_zero3.img",
        "appendPartitions": appendPartitions,

        "boot_partition_size": __main__.current_project.size_boot_partition,
        "boot_partition_minsize": __main__.current_project.minsize_boot_partition,
        "boot_partition_name": "BOOT",

        "kernel_args_auto": True,
        "kernel_rootfs_auto": "manual",
        "kernel_args": exclude_string(cmdline + f" {getWaitFbStr(False)}", __main__.current_project.exclude_cmdline) # why is "waitFbBeforeModules" here? because in this FUCKING Chinese board, half of the peripherals start with a fucking delay, and it should be initialized by the time plymouth is launched
    })
