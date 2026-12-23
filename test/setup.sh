#!/bin/bash
# Prepares a fresh Ubuntu VM for building and testing. Needs sudo, and network once.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq clang lld gcc make python3 musl-dev debootstrap strace xz-utils
command -v blood || [ -x ~/.blood/bin/blood ] || { curl -fsSL https://github.com/anomalyco/blood/raw/v0.0.20/tools/install/install.sh -o /tmp/blood.sh && sh /tmp/blood.sh; }
[ -d /srv/deb/usr ] || sudo debootstrap --variant=minbase --include=gcc,make,libc6-dev,python3,perl,file,gperf,texinfo,dejagnu,zsh,locales trixie /srv/deb http://deb.debian.org/debian
sudo chroot /srv/deb localedef -i en_US -f UTF-8 en_US.UTF-8
for m in proc dev dev/pts home dev/shm; do mountpoint -q "/srv/deb/$m" || sudo mount --bind "/$m" "/srv/deb/$m"; done
sudo chmod 1777 /srv/deb/tmp /dev/shm
sudo chroot /srv/deb useradd -u "$(id -u)" -m tester 2>/dev/null || true
for t in grep find; do
  gcc -O2 -w -static -DTOOL="\"$t\"" "$here/wrap.c" -o "/tmp/wrap-$t"
  [ -e "/srv/deb/usr/bin/$t.real" ] || sudo mv "/srv/deb/usr/bin/$t" "/srv/deb/usr/bin/$t.real"
  sudo cp "/tmp/wrap-$t" "/srv/deb/usr/bin/$t"
done
echo "ready: sudo chroot --userspec=$(id -u):$(id -g) /srv/deb env -i HOME=/tmp PATH=/usr/bin:/bin LC_ALL=C.UTF-8 bash"
