#!/usr/bin/env bash
# Il commit completo di giorgialari/memdoria per un ramo o un'etichetta (un commit completo passa così com'è).
# Chiave di sola lettura del repository in $K (credenziale di Jenkins). Stampa solo il commit.
set -eu
rif=$1
if [[ $rif =~ ^[0-9a-f]{40}$ ]]; then echo "$rif"; exit 0; fi
qui=$(cd "$(dirname "$0")" && pwd)
export GIT_SSH_COMMAND="ssh -i $K -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=$qui/known_hosts"
c=$(git ls-remote git@github.com:giorgialari/memdoria.git "refs/heads/$rif" "refs/tags/$rif^{}" "refs/tags/$rif" | head -1 | cut -f1)
[ -n "$c" ] || { echo "«$rif» non è un ramo né un'etichetta di memdoria (un commit va scritto per intero)" >&2; exit 1; }
echo "$c"
