#!/usr/bin/env bash
set -euo pipefail

if [[ ${EUID} -ne 0 ]]; then
  echo "Please run as root: sudo $0" >&2
  exit 1
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

echo "==> 1. Disabling unnecessary boot services..."
for svc in preload.service cups.service; do
  if systemctl list-unit-files "$svc" >/dev/null 2>&1; then
    systemctl disable --now "$svc" || true
  fi
done

if systemctl list-unit-files cups.socket >/dev/null 2>&1; then
  systemctl enable --now cups.socket || true
fi

if systemctl list-unit-files NetworkManager-wait-online.service >/dev/null 2>&1; then
  systemctl disable NetworkManager-wait-online.service || true
fi

echo "==> 2. Installing ZRAM and VM sysctl configuration..."
install -Dm644 "$SCRIPT_DIR/etc/systemd/zram-generator.conf" /etc/systemd/zram-generator.conf
install -Dm644 "$SCRIPT_DIR/etc/sysctl.d/99-vm-zram-parameters.conf" /etc/sysctl.d/99-vm-zram-parameters.conf
sysctl --system >/dev/null
systemctl daemon-reload
if swapon --show=NAME --noheadings | grep -qx '/dev/zram0'; then
  if swapoff /dev/zram0 2>/dev/null; then
    systemctl restart systemd-zram-setup@zram0.service || true
  else
    echo "    Note: /dev/zram0 is currently in use; new zram settings will apply after reboot."
  fi
else
  systemctl restart systemd-zram-setup@zram0.service || true
fi

echo "==> 3. Configuring volatile journald and reclaiming stale /var/log/journal..."
install -Dm644 "$SCRIPT_DIR/etc/systemd/journald.conf.d/10-volatile.conf" \
  /etc/systemd/journald.conf.d/10-volatile.conf
systemctl restart systemd-journald
if [[ -d /var/log/journal ]]; then
  rm -rf /var/log/journal
  echo "    Removed /var/log/journal."
fi

echo "==> 4. Pinning Intel VA-API driver (iHD) in /etc/environment..."
touch /etc/environment
if grep -qE '^LIBVA_DRIVER_NAME=' /etc/environment; then
  sed -i 's/^LIBVA_DRIVER_NAME=.*/LIBVA_DRIVER_NAME=iHD/' /etc/environment
else
  printf '\nLIBVA_DRIVER_NAME=iHD\n' >> /etc/environment
fi

echo "==> 5. Switching root (/) mount in /etc/fstab from relatime to noatime..."
if awk '$1 !~ /^#/ && $2 == "/" && $4 ~ /relatime/' /etc/fstab | grep -q .; then
  cp -n /etc/fstab /etc/fstab.bak
  awk '
    $1 !~ /^#/ && $2 == "/" { sub(/relatime/, "noatime", $4) }
    { print }
  ' OFS='\t' /etc/fstab > /etc/fstab.tmp
  if findmnt --verify --tab-file /etc/fstab.tmp >/dev/null; then
    mv /etc/fstab.tmp /etc/fstab
    mount -o remount,noatime /
    echo "    Updated /etc/fstab and remounted / with noatime (backup at /etc/fstab.bak)."
  else
    rm -f /etc/fstab.tmp
    echo "    WARNING: fstab verification failed; leaving /etc/fstab unchanged." >&2
  fi
else
  echo "    /etc/fstab root entry already does not use relatime."
fi

echo "==> 6. Installing optimized pacman.conf and pruning strictly unused firmware..."
cp -n /etc/pacman.conf /etc/pacman.conf.bak
if pacman-conf --config "$SCRIPT_DIR/etc/pacman.conf" >/dev/null; then
  install -Dm644 "$SCRIPT_DIR/etc/pacman.conf" /etc/pacman.conf
  echo "    Installed /etc/pacman.conf (backup at /etc/pacman.conf.bak)."
else
  echo "    WARNING: pacman.conf validation failed; leaving /etc/pacman.conf unchanged." >&2
fi

for fw_pkg in linux-firmware-intel linux-firmware-realtek linux-firmware-other; do
  if pacman -Q "$fw_pkg" >/dev/null 2>&1; then
    pacman -D --asexplicit "$fw_pkg" >/dev/null
  fi
done
if pacman -Q linux-firmware >/dev/null 2>&1; then
  echo "    Removing linux-firmware metapackage and 9 strictly unused vendor firmware packages..."
  pacman -Rs linux-firmware
fi
if pacman -Q linux-firmware-intel >/dev/null 2>&1; then
  echo "    Reinstalling linux-firmware-intel to apply zero-risk pacman NoExtract rules..."
  pacman -S --noconfirm linux-firmware-intel || \
    echo "    Note: could not reinstall linux-firmware-intel now; NoExtract will apply on next upgrade."
fi

echo "==> 7. Enabling paccache.timer and cleaning pacman cache..."
if systemctl list-unit-files paccache.timer >/dev/null 2>&1; then
  systemctl enable --now paccache.timer
fi
if command -v paccache >/dev/null 2>&1; then
  paccache -rk2
  paccache -ruk0
fi

echo "==> 8. Enabling unprivileged Intel GPU/CPU power reporting (RAPL + intel_gpu_top)..."
install -Dm644 "$SCRIPT_DIR/etc/udev/rules.d/99-intel-rapl.rules" \
  /etc/udev/rules.d/99-intel-rapl.rules
install -Dm644 "$SCRIPT_DIR/etc/tmpfiles.d/intel-rapl.conf" \
  /etc/tmpfiles.d/intel-rapl.conf
install -Dm644 "$SCRIPT_DIR/etc/pacman.d/hooks/intel-gpu-top-cap.hook" \
  /etc/pacman.d/hooks/intel-gpu-top-cap.hook
udevadm control --reload-rules
udevadm trigger --subsystem-match=powercap
systemd-tmpfiles --create /etc/tmpfiles.d/intel-rapl.conf
if [[ -x /usr/bin/intel_gpu_top ]]; then
  setcap cap_perfmon=ep /usr/bin/intel_gpu_top
fi

echo "==> 9. Checking for orphaned packages..."
mapfile -t ORPHANS < <(pacman -Qdtq 2>/dev/null || true)
if (( ${#ORPHANS[@]} > 0 )); then
  echo "    Orphans found: ${ORPHANS[*]}"
  pacman -Rns "${ORPHANS[@]}"
else
  echo "    No orphaned packages found."
fi

echo "==> Done! Current status:"
zramctl || true
sysctl vm.swappiness vm.watermark_boost_factor vm.watermark_scale_factor vm.page-cluster
ls -l /sys/class/powercap/intel-rapl:0/energy_uj /sys/class/powercap/intel-rapl:0:1/energy_uj 2>/dev/null || true
free -h
df -h /
