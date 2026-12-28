#!/bin/bash
# Nagebootst tailscale voor telefoon-e2e.cjs: vraagt eerst om toestemming en lukt zodra het bestand <dit pad>.goed bestaat.
if [ "$1" = status ];then echo '{"BackendState":"Running","Self":{"DNSName":"een-lange-naam-vps-1234.tail1a2b3c.ts.net."},"CertDomains":["een-lange-naam-vps-1234.tail1a2b3c.ts.net"]}';exit 0;fi
[ -e "$0.goed" ]&&exit 0
printf 'Serve is not enabled on your tailnet.\nTo enable, visit:\n\n   https://login.tailscale.com/f/serve?node=test\n';exit 1
