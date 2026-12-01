setenv bootm_size 0x20000000
sysboot ${devtype} ${devnum}:${distro_bootpart} any ${scriptaddr} /start.conf
