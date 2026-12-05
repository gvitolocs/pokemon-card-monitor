#!/usr/bin/env bash
# Rifiuta i valori letterali delle credenziali nei file tracciati.
# Stampa solo file:riga, mai il valore trovato.
set -uo pipefail
export LC_ALL=C

SELF="scripts/check-no-credentials.sh"
SELF_TEST="scripts/check-no-credentials.test.sh"
CRED_NAMES=(RESEND_API_KEY CARDTRADER_TOKEN)
LITERAL=""
violazioni=0
declare -A gia_visti=()

top="$(git rev-parse --show-toplevel 2>/dev/null)" || {
    echo "check-no-credentials: qui non c'e nessuna repository git." >&2
    exit 2
}
cd "$top" || exit 2

report() {
    local key="$1"
    [[ -n "${gia_visti[$key]+x}" ]] && return 0
    gia_visti[$key]=1
    printf '%s\n' "$key" >&2
    violazioni=$((violazioni + 1))
}

ltrim() {
    local s="$1"
    printf '%s' "${s#"${s%%[![:space:]]*}"}"
}

# Dopo il primo ":=" o "=" che segue il nome: ritorna 1 se il nome non e seguito
# da un segno di assegnazione.
dopo_il_nome() {
    local linea="$1" name="$2" resto
    resto="${linea#*"$name"}"
    [[ "$resto" != "$linea" ]] || return 1
    resto="$(ltrim "$resto")"
    printf '%s' "$resto"
}

# Estrae un valore letterale da cio che segue il segno di assegnazione.
# Ritorna 1 quando il valore non e un letterale (riferimento a variabile,
# chiamata di funzione, blocco YAML, valore vuoto).
estrai_letterale() {
    local v="$1" tok
    LITERAL=""
    case "$v" in
        '"'*) LITERAL="${v#\"}"; LITERAL="${LITERAL%%\"*}"; return 0 ;;
        "'"*) LITERAL="${v#\'}"; LITERAL="${LITERAL%%\'*}"; return 0 ;;
        '$'*|'`'*|'|'*|'>'*|'&'*) return 1 ;;
    esac
    tok="${v%%#*}"
    case "$tok" in
        *"("*) return 1 ;;
    esac
    tok="$(ltrim "$tok")"
    tok="${tok%%[[:space:]]*}"
    [[ -z "$tok" ]] && return 1
    LITERAL="$tok"
    return 0
}

# Un valore e vietato quando non e vuoto e non e un segnaposto della documentazione.
valore_vietato() {
    local v="$1"
    [[ -z "$v" ]] && return 1
    case "$v" in
        your_resend_api_key | your_cardtrader_token) return 1 ;;
    esac
    return 0
}

# Assegnazioni: NAME=value, NAME = "value", set NAME=value, export NAME="value",
# $env:NAME="value".
scansiona_assegnamenti() {
    local f="$1" name hit riga linea resto
    for name in "${CRED_NAMES[@]}"; do
        while IFS= read -r hit; do
            riga="${hit%%:*}"
            linea="${hit#*:}"
            resto="$(dopo_il_nome "$linea" "$name")" || continue
            [[ "${resto:0:1}" == "=" ]] || continue
            resto="$(ltrim "${resto:1}")"
            case "${resto:0:1}" in
                "=" | "!") continue ;;
            esac
            estrai_letterale "$resto" || continue
            valore_vietato "$LITERAL" && report "$f:$riga"
        done < <(grep -nE "(^|[^A-Za-z0-9_])${name}[[:space:]]*=" -- "$f" 2>/dev/null)
    done
}

# Mappature stile YAML: NAME: value, "NAME": value.
scansiona_mappature() {
    local f="$1" name hit riga linea resto
    for name in "${CRED_NAMES[@]}"; do
        while IFS= read -r hit; do
            riga="${hit%%:*}"
            linea="${hit#*:}"
            resto="$(dopo_il_nome "$linea" "$name")" || continue
            resto="${resto#\"}"
            resto="${resto#\'}"
            [[ "${resto:0:1}" == ":" ]] || continue
            resto="$(ltrim "${resto:1}")"
            estrai_letterale "$resto" || continue
            valore_vietato "$LITERAL" && report "$f:$riga"
        done < <(grep -nE "^[[:space:]]*(-[[:space:]]+)?\"?${name}\"?[[:space:]]*:[[:space:]]*[^[:space:]]" -- "$f" 2>/dev/null)
    done
}

# Default di getenv("NAME", ...): un valore di fallback non e ammesso.
scansiona_default_getenv() {
    local f="$1" name hit riga linea dopo quote
    for name in "${CRED_NAMES[@]}"; do
        while IFS= read -r hit; do
            riga="${hit%%:*}"
            linea="${hit#*:}"
            [[ "$linea" == *getenv* ]] || continue
            dopo="${linea#*getenv}"
            [[ "$dopo" == *,* ]] || continue
            dopo="${dopo#*,}"
            dopo="$(ltrim "$dopo")"
            dopo="${dopo%%)*}"
            quote="${dopo:0:1}"
            case "$quote" in
                '"' | "'")
                    dopo="${dopo:1}"
                    dopo="${dopo%%"$quote"*}"
                    ;;
                *)
                    dopo="${dopo%%#*}"
                    dopo="$(ltrim "$dopo")"
                    dopo="${dopo%%[[:space:]]*}"
                    case "$dopo" in
                        None | False) continue ;;
                    esac
                    ;;
            esac
            valore_vietato "$dopo" && report "$f:$riga"
        done < <(grep -nE "getenv[[:space:]]*\([[:space:]]*[\"']?${name}[\"']?[[:space:]]*,[[:space:]]*[^[:space:]]" -- "$f" 2>/dev/null)
    done
}

# Forme di credenziale: API key tipo re_..., JWT tipo eyJ....
# Qui -a processa anche i file binari: conta solo numero di riga, mai il contenuto.
scansiona_forme() {
    local f="$1" hit
    while IFS= read -r hit; do
        report "$f:${hit%%:*}"
    done < <(grep -naE 're_[A-Za-z0-9_]{20,}' -- "$f" 2>/dev/null)
    while IFS= read -r hit; do
        report "$f:${hit%%:*}"
    done < <(grep -naE 'eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.' -- "$f" 2>/dev/null)
}

while IFS= read -r -d '' file; do
    [[ -n "$file" ]] || continue
    case "$file" in
        "$SELF" | "$SELF_TEST") continue ;;
    esac
    [[ -f "$file" ]] || continue
    scansiona_assegnamenti "$file"
    scansiona_mappature "$file"
    scansiona_default_getenv "$file"
    scansiona_forme "$file"
done < <(git ls-files -z)

if ((violazioni > 0)); then
    echo "check-no-credentials: $violazioni righe con credenziali letterali (solo file:riga, mai il valore)." >&2
    exit 1
fi
echo "check-no-credentials: nessun valore letterale di credenziale nei file tracciati."
exit 0
