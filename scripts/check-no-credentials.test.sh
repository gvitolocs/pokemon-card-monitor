#!/usr/bin/env bash
# Test per scripts/check-no-credentials.sh.
# Crea repository usa-e-getta sotto $TMPDIR e le distrugge all'uscita, anche in caso di errore.
set -uo pipefail
export LC_ALL=C

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CHECK="$script_dir/check-no-credentials.sh"
[[ -f "$CHECK" ]] || {
    echo "MANCANTE: $CHECK" >&2
    exit 1
}

# Valori finti, usati solo per verificare che non vengano mai stampati.
FINTA_KEY='re_A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6'
FINTO_JWT='eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJjYXJ0ZSIsInR5cCI6ImFjY2VzcyJ9.abcdefghijklmnopqrstuvwxyz'
MARCATORE='***REMOVED***'

sandbox="$(mktemp -d "${TMPDIR:-/tmp}/check-no-credentials.XXXXXX")" || exit 1
cleanup() {
    chmod -R u+rwX "$sandbox" 2>/dev/null
    rm -rf "$sandbox"
}
trap cleanup EXIT INT TERM

pass=0
fallimenti=0
REPO=""
OUT=""
RC=0

nuova_repo() {
    REPO="$sandbox/$1"
    mkdir -p "$REPO"
    git -C "$REPO" init -q
}

scrivi() {
    mkdir -p "$(dirname "$REPO/$1")"
    printf '%s\n' "$2" > "$REPO/$1"
}

traccia() {
    git -C "$REPO" add -A
    GIT_AUTHOR_NAME=test GIT_AUTHOR_EMAIL=test@example.com \
        GIT_COMMITTER_NAME=test GIT_COMMITTER_EMAIL=test@example.com \
        git -C "$REPO" commit -q -m "test: stato iniziale"
}

esegui() {
    OUT="$(cd "$REPO" && bash "$CHECK" 2>&1)"
    RC=$?
}

fallito() {
    fallimenti=$((fallimenti + 1))
    printf 'FALLITO: %s\n' "$1" >&2
    printf '  uscita=%s\n' "$RC" >&2
    printf '  output=%s\n' "$OUT" >&2
}

# Il check deve dire 0.
deve_passare() {
    local caso="$1"
    esegui
    if ((RC != 0)); then
        fallito "$caso: uscita attesa 0"
    else
        pass=$((pass + 1))
        printf 'ok: %s\n' "$caso"
    fi
}

# Il check deve dire 1, nominare ogni file:riga atteso e non stampare mai il valore.
deve_fallire() {
    local caso="$1" valore="$2"
    shift 2
    esegui
    if ((RC != 1)); then
        fallito "$caso: uscita attesa 1"
        return
    fi
    local atteso
    for atteso in "$@"; do
        if ! printf '%s\n' "$OUT" | grep -qxF "$atteso"; then
            fallito "$caso: manca l'attesa '$atteso'"
            return
        fi
    done
    if [[ -n "$valore" ]] && printf '%s\n' "$OUT" | grep -qF "$valore"; then
        fallito "$caso: il valore compare nell'output"
        return
    fi
    pass=$((pass + 1))
    printf 'ok: %s\n' "$caso"
}

# ---------------------------------------------------------------- pulito

nuova_repo pulito
scrivi config.env '# Config
RESEND_API_KEY=your_resend_api_key
CARDTRADER_TOKEN=your_cardtrader_token
EMAIL_TO=owner@example.com'
scrivi render.yaml 'envVars:
  - key: RESEND_API_KEY
    sync: false
  - key: CARDTRADER_TOKEN
    sync: false'
scrivi monitor_continuous.py 'import os
RESEND_API_KEY = os.getenv("RESEND_API_KEY")
TOKEN = os.getenv("CARDTRADER_TOKEN")
EMAIL_CONFIGURED = bool(RESEND_API_KEY and TOKEN)'
traccia
deve_passare "repository pulita passa"

# ------------------------------------------------- forme vietate: assegnazioni

nuova_repo dotenv-resend
scrivi config.env "RESEND_API_KEY=$FINTA_KEY"
traccia
deve_fallire "assegnazione NAME=value (RESEND_API_KEY)" "$FINTA_KEY" "config.env:1"

nuova_repo dotenv-cardtrader
scrivi config.env "# sopra
CARDTRADER_TOKEN=$FINTA_KEY"
traccia
deve_fallire "assegnazione NAME=value (CARDTRADER_TOKEN)" "$FINTA_KEY" "config.env:2"

nuova_repo dotenv-marcatore
scrivi config.env "RESEND_API_KEY=$MARCATORE"
traccia
deve_fallire "valore segnaposto del messaggio di rimozione" "$MARCATORE" "config.env:1"

nuova_repo mappatura-yaml
scrivi deploy.yml "service:
  env:
    RESEND_API_KEY: $FINTA_KEY"
traccia
deve_fallire "mappatura NAME: value" "$FINTA_KEY" "deploy.yml:3"

nuova_repo powershell
scrivi avvia.ps1 "\$env:CARDTRADER_TOKEN=\"$FINTA_KEY\""
traccia
deve_fallire 'forma PowerShell $env:NAME="value"' "$FINTA_KEY" "avvia.ps1:1"

nuova_repo cmd
scrivi avvia.bat "@echo off
set RESEND_API_KEY=$FINTA_KEY"
traccia
deve_fallire "forma CMD set NAME=value" "$FINTA_KEY" "avvia.bat:2"

nuova_repo export-shell
scrivi avvia.sh "#!/bin/sh
export CARDTRADER_TOKEN=\"$FINTA_KEY\""
traccia
deve_fallire 'forma shell export NAME="value"' "$FINTA_KEY" "avvia.sh:2"

nuova_repo python-assegnamento
scrivi config.py "RESEND_API_KEY = \"$FINTA_KEY\""
traccia
deve_fallire "assegnazione Python NAME = \"value\"" "$FINTA_KEY" "config.py:1"

nuova_repo python-getenv-letterale
scrivi app.py 'import os
TOKEN = os.getenv("CARDTRADER_TOKEN", "'"$FINTA_KEY"'")'
traccia
deve_fallire 'default letterale in os.getenv("NAME", "value")' "$FINTA_KEY" "app.py:2"

nuova_repo python-getenv-identificatore
scrivi app.py 'import os
DEFAULT_TOKEN = "'"$FINTA_KEY"'"
TOKEN = os.getenv("CARDTRADER_TOKEN", DEFAULT_TOKEN)'
traccia
deve_fallire "default di os.getenv che punta a una costante" "$FINTA_KEY" "app.py:3"

# ------------------------------------------- forme vietate: forma della stringa

nuova_repo forma-api-key
scrivi NOTE.md "chiave storica: $FINTA_KEY"
traccia
deve_fallire "stringa di forma re_..." "$FINTA_KEY" "NOTE.md:1"

nuova_repo forma-jwt
scrivi NOTE.md "token storico: $FINTO_JWT"
traccia
deve_fallire "stringa di forma JWT eyJ..." "$FINTO_JWT" "NOTE.md:1"

nuova_repo annidato
scrivi docs/esempi.env "CARDTRADER_TOKEN=$FINTA_KEY"
traccia
deve_fallire "file in sottodirectory nominato con il percorso" "$FINTA_KEY" "docs/esempi.env:1"

nuova_repo binario
printf 'test\x00\x01%s\x00fine\n' "$FINTO_JWT" > "$REPO/blob.bin"
traccia
deve_fallire "forma JWT anche in un file binario" "$FINTO_JWT" "blob.bin:1"

# ------------------------------------------------------- valori ammessi

nuova_repo segnaposto
scrivi config.env "RESEND_API_KEY=your_resend_api_key
CARDTRADER_TOKEN=your_cardtrader_token"
scrivi avvia.ps1 "\$env:RESEND_API_KEY=\"your_resend_api_key\"
\$env:CARDTRADER_TOKEN=\"your_cardtrader_token\""
scrivi avvia.bat "set RESEND_API_KEY=your_resend_api_key
set CARDTRADER_TOKEN=your_cardtrader_token"
scrivi avvia.sh "export RESEND_API_KEY=\"your_resend_api_key\"
export CARDTRADER_TOKEN='your_cardtrader_token'"
scrivi deploy.yml "RESEND_API_KEY: your_resend_api_key
CARDTRADER_TOKEN: your_cardtrader_token"
scrivi app.py 'RESEND_API_KEY = "your_resend_api_key"
TOKEN = os.getenv("CARDTRADER_TOKEN", "your_cardtrader_token")'
traccia
deve_passare "i segnaposto della documentazione passano"

nuova_repo vuoto
scrivi config.env 'RESEND_API_KEY=
CARDTRADER_TOKEN=""'
scrivi app.py 'RESEND_API_KEY = os.getenv("RESEND_API_KEY")
TOKEN = os.getenv("CARDTRADER_TOKEN", None)'
traccia
deve_passare "valori vuoti e letture dall'ambiente passano"

nuova_repo altro-nome
scrivi config.env "DEFAULT_TOKEN=$FINTA_KEY"
traccia
deve_fallire "una costante che porta il valore vietato resta rilevata dalla forma re_" "$FINTA_KEY" "config.env:1"

# -------------------------------------------------- esclusione del check

nuova_repo escluso
scrivi scripts/check-no-credentials.sh "#!/usr/bin/env bash
# esempio nella documentazione del check: RESEND_API_KEY=$FINTA_KEY"
scrivi scripts/check-no-credentials.test.sh "#!/usr/bin/env bash
# esempio nella documentazione del test: CARDTRADER_TOKEN=$FINTA_KEY"
traccia
deve_passare "lo script di check e il suo test sono esclusi dalla scansione"

# ------------------------------------------------- repository reale del ramo

nuova_repo ramo
scrivi README.md "$(cat "$script_dir/../README.md")"
scrivi config.env "$(cat "$script_dir/../config.env")"
scrivi render.yaml "$(cat "$script_dir/../render.yaml")"
scrivi monitor_continuous.py "$(cat "$script_dir/../monitor_continuous.py")"
traccia
deve_passare "i file del ramo superano la scansione in una repository pulita"

printf '\ncheck-no-credentials.test.sh: %s controlli passati, %s falliti\n' "$pass" "$fallimenti"
((fallimenti == 0)) || exit 1
exit 0
