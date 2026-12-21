#!/usr/bin/env bash
set -euo pipefail

# P04 containment is intentionally scoped to one dedicated lab account.
# P04_LOG_FILE is a test hook; production uses the Wazuh Active Response log.
LOG_FILE="${P04_LOG_FILE:-/var/ossec/logs/active-responses.log}"
TARGET_USER="p04-labuser"
ADMIN_USER="aralrez"
EXPECTED_AGENT_ID="001"
ACCOUNT_EXPIRE_DATE="1970-01-02"
ACCOUNT_EXPIRE_DAY="1"
umask 077

log_event() {
  printf '%s [P04-ActiveResponse] %s\n' "$(date -Is)" "$*" >> "$LOG_FILE"
}

fail() {
  log_event "ERROR: $*"
  exit 1
}

if ! IFS= read -r INPUT_JSON; then
  log_event "ERROR: missing JSON input"
  exit 1
fi

for required in jq id passwd usermod getent sshd loginctl pgrep; do
  command -v "$required" >/dev/null 2>&1 || fail "required command is missing: $required"
done

if ! jq -e . >/dev/null 2>&1 <<< "$INPUT_JSON"; then
  log_event "ERROR: invalid JSON input"
  exit 1
fi

COMMAND="$(jq -r '.command // empty' <<< "$INPUT_JSON")"
RULE_ID="$(jq -r '.parameters.alert.rule.id // empty' <<< "$INPUT_JSON")"
AGENT_ID="$(jq -r '.parameters.alert.agent.id // empty' <<< "$INPUT_JSON")"
AUID="$(jq -r '.parameters.alert.audit.auid // .parameters.alert.data.audit.auid // empty' <<< "$INPUT_JSON")"

[[ "$COMMAND" == "add" ]] || { log_event "SKIP: unsupported command '${COMMAND:-empty}'"; exit 0; }
[[ "$RULE_ID" == "100042" ]] || { log_event "SKIP: unexpected rule ID '${RULE_ID:-empty}'"; exit 0; }
[[ "$AGENT_ID" == "$EXPECTED_AGENT_ID" ]] || { log_event "SKIP: unexpected Agent ID '${AGENT_ID:-empty}'"; exit 0; }
[[ "$AUID" =~ ^[0-9]+$ ]] || { log_event "SKIP: missing or invalid audit.auid"; exit 0; }

id "$TARGET_USER" >/dev/null 2>&1 || fail "allow-listed account does not exist: $TARGET_USER"
id "$ADMIN_USER" >/dev/null 2>&1 || fail "administrator account does not exist: $ADMIN_USER"
TARGET_UID="$(id -u "$TARGET_USER")"
ADMIN_UID="$(id -u "$ADMIN_USER")"
[[ "$TARGET_UID" =~ ^[0-9]+$ && "$ADMIN_UID" =~ ^[0-9]+$ ]] || fail "account UID lookup returned a non-numeric value"
[[ "$TARGET_UID" -ge 1000 && "$TARGET_UID" != "$ADMIN_UID" ]] || fail "target UID is unsafe (target=$TARGET_UID admin=$ADMIN_UID)"
[[ "$AUID" == "$TARGET_UID" ]] || {
  log_event "SKIP: alert AUID $AUID does not match $TARGET_USER UID $TARGET_UID"
  exit 0
}

# Public-key authentication is subject to PAM account checks only when UsePAM is
# enabled. Refuse containment if the effective daemon setting does not confirm it.
SSH_USE_PAM="$(sshd -T 2>/dev/null | awk 'tolower($1) == "usepam" { print tolower($2); exit }')"
[[ "$SSH_USE_PAM" == "yes" ]] || fail "effective sshd UsePAM is not yes; refusing because SSH public-key account checks are not guaranteed"

SHADOW_ENTRY="$(getent shadow "$TARGET_USER" 2>/dev/null || true)"
[[ -n "$SHADOW_ENTRY" ]] || fail "shadow entry is unavailable for $TARGET_USER"
IFS=: read -r SHADOW_NAME SHADOW_HASH SHADOW_LAST SHADOW_MIN SHADOW_MAX SHADOW_WARN SHADOW_INACTIVE SHADOW_EXPIRE SHADOW_FLAG <<< "$SHADOW_ENTRY"
[[ "$SHADOW_NAME" == "$TARGET_USER" ]] || fail "shadow entry does not match the fixed target account"

PASSWORD_STATE="$(passwd -S "$TARGET_USER" | awk '{print $2}')"
case "$PASSWORD_STATE" in
  P|L) ;;
  *) fail "refusing unexpected password state '$PASSWORD_STATE' for $TARGET_USER" ;;
esac

case "${SHADOW_EXPIRE:-}" in
  ""|-1|"$ACCOUNT_EXPIRE_DAY") ;;
  *) fail "refusing to overwrite pre-existing account expiration value '${SHADOW_EXPIRE}'" ;;
esac

# Stage 1: block password authentication.
if [[ "$PASSWORD_STATE" == "P" ]]; then
  passwd -l "$TARGET_USER" || fail "passwd -l failed for $TARGET_USER"
fi
NEW_PASSWORD_STATE="$(passwd -S "$TARGET_USER" | awk '{print $2}')"
[[ "$NEW_PASSWORD_STATE" == "L" ]] || fail "password state after lock is '$NEW_PASSWORD_STATE', expected L"

# Stage 2: expire the account. With effective UsePAM=yes, sshd runs PAM account
# processing for all authentication methods, including public-key auth.
if [[ "${SHADOW_EXPIRE:-}" != "$ACCOUNT_EXPIRE_DAY" ]]; then
  usermod --expiredate "$ACCOUNT_EXPIRE_DATE" "$TARGET_USER" || fail "usermod account expiration failed"
fi
NEW_SHADOW_ENTRY="$(getent shadow "$TARGET_USER" 2>/dev/null || true)"
[[ -n "$NEW_SHADOW_ENTRY" ]] || fail "cannot verify account expiration after usermod"
IFS=: read -r NEW_SHADOW_NAME _ _ _ _ _ _ NEW_SHADOW_EXPIRE _ <<< "$NEW_SHADOW_ENTRY"
[[ "$NEW_SHADOW_NAME" == "$TARGET_USER" && "$NEW_SHADOW_EXPIRE" == "$ACCOUNT_EXPIRE_DAY" ]] || fail "account expiration verification failed (observed '${NEW_SHADOW_EXPIRE:-empty}')"

# Stage 3: terminate every active session and check for remaining processes.
loginctl terminate-user "$TARGET_USER" || fail "loginctl terminate-user failed for $TARGET_USER"
for attempt in 1 2 3; do
  if ! pgrep -u "$TARGET_UID" >/dev/null 2>&1; then
    break
  fi
  sleep 1
done
if pgrep -u "$TARGET_UID" >/dev/null 2>&1; then
  log_event "WARN: processes remain after terminate-user; issuing SIGKILL"
  loginctl --signal=SIGKILL kill-user "$TARGET_USER" || fail "loginctl kill-user failed for $TARGET_USER"
fi
if pgrep -u "$TARGET_UID" >/dev/null 2>&1; then
  fail "processes still exist for $TARGET_USER after session termination and SIGKILL"
fi

log_event "CONTAINED account=$TARGET_USER uid=$TARGET_UID rule=$RULE_ID auid=$AUID password=$NEW_PASSWORD_STATE expire_day=$ACCOUNT_EXPIRE_DAY sessions=terminated remaining_processes=0"
