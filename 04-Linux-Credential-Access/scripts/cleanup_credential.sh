#!/usr/bin/env bash
set -euo pipefail

TARGET_USER="p04-labuser"
ADMIN_USER="aralrez"
ACCOUNT_EXPIRE_DAY="1"

if [[ "$EUID" -ne 0 ]]; then
  echo "Run with sudo: sudo $0" >&2
  exit 1
fi

for required in id passwd usermod getent; do
  command -v "$required" >/dev/null 2>&1 || {
    echo "ERROR: required command is missing: $required" >&2
    exit 1
  }
done

password_state() { passwd -S "$1" | awk '{print $2}'; }
shadow_expire_day() {
  local entry name hash last min max warn inactive expire flag
  entry="$(getent shadow "$1")" || return 1
  [[ -n "$entry" ]] || return 1
  IFS=: read -r name hash last min max warn inactive expire flag <<< "$entry"
  [[ "$name" == "$1" ]] || return 1
  printf '%s' "${expire:-}"
}

id "$TARGET_USER" >/dev/null 2>&1 || { echo "ERROR: $TARGET_USER does not exist; refusing cleanup." >&2; exit 1; }
id "$ADMIN_USER" >/dev/null 2>&1 || { echo "ERROR: $ADMIN_USER does not exist; refusing cleanup." >&2; exit 1; }
TARGET_UID="$(id -u "$TARGET_USER")"
ADMIN_UID="$(id -u "$ADMIN_USER")"
[[ "$TARGET_UID" =~ ^[0-9]+$ && "$ADMIN_UID" =~ ^[0-9]+$ && "$TARGET_UID" -ge 1000 && "$TARGET_UID" != "$ADMIN_UID" ]] || {
  echo "ERROR: unsafe target/admin UID relationship; no account changed." >&2
  exit 1
}

ADMIN_BEFORE="$(password_state "$ADMIN_USER")"
[[ "$ADMIN_BEFORE" == "P" ]] || {
  echo "ERROR: $ADMIN_USER must be P (observed $ADMIN_BEFORE); no account changed." >&2
  exit 1
}

TARGET_BEFORE="$(password_state "$TARGET_USER")"
case "$TARGET_BEFORE" in
  L|P) ;;
  *) echo "ERROR: unexpected state $TARGET_BEFORE for $TARGET_USER; refusing." >&2; exit 1 ;;
esac

EXPIRY_BEFORE="$(shadow_expire_day "$TARGET_USER")" || {
  echo "ERROR: cannot read the target shadow entry; refusing cleanup." >&2
  exit 1
}
case "$EXPIRY_BEFORE" in
  "$ACCOUNT_EXPIRE_DAY"|""|-1) ;;
  *) echo "ERROR: unexpected account expiration '$EXPIRY_BEFORE'; refusing to overwrite it." >&2; exit 1 ;;
esac

# Unlock the password first. If clearing the expiry date fails, PAM account
# expiry still prevents login; a subsequent cleanup run can safely retry.
if [[ "$TARGET_BEFORE" == "L" ]]; then
  passwd -u "$TARGET_USER"
fi
if [[ "$EXPIRY_BEFORE" == "$ACCOUNT_EXPIRE_DAY" ]]; then
  usermod --expiredate "" "$TARGET_USER"
fi

TARGET_AFTER="$(password_state "$TARGET_USER")"
ADMIN_AFTER="$(password_state "$ADMIN_USER")"
EXPIRY_AFTER="$(shadow_expire_day "$TARGET_USER")" || {
  echo "ERROR: cannot verify target shadow entry after recovery." >&2
  exit 1
}
[[ "$TARGET_AFTER" == "P" ]] || { echo "ERROR: recovery state for $TARGET_USER is $TARGET_AFTER, expected P." >&2; exit 1; }
[[ -z "$EXPIRY_AFTER" || "$EXPIRY_AFTER" == "-1" ]] || {
  echo "ERROR: account expiration remains '$EXPIRY_AFTER'; expected never." >&2
  exit 1
}
[[ "$ADMIN_AFTER" == "P" ]] || { echo "CRITICAL: $ADMIN_USER is $ADMIN_AFTER, expected P." >&2; exit 1; }
printf 'RECOVERY VERIFIED\n%s: password=%s expiry=never\n%s: password=%s\n' \
  "$TARGET_USER" "$TARGET_AFTER" "$ADMIN_USER" "$ADMIN_AFTER"
