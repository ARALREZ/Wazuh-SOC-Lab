#!/usr/bin/env bash
# Read-only baseline verifier for the Wazuh SOC Lab.
# Usage: sudo ./verify-baseline.sh manager|agent
set -uo pipefail

ROLE="${1:-}"
EXPECTED_WAZUH_VERSION="${EXPECTED_WAZUH_VERSION:-4.14.10-1}"
EXPECTED_FILEBEAT_VERSION="${EXPECTED_FILEBEAT_VERSION:-7.10.2-2}"
EXPECTED_MANAGER="${EXPECTED_MANAGER:-192.168.122.178}"
EXPECTED_AGENT_ID="${EXPECTED_AGENT_ID:-001}"
EXPECTED_API_BIND="${EXPECTED_API_BIND:-127.0.0.1}"
PASS_COUNT=0
FAIL_COUNT=0
WARN_COUNT=0

pass() { printf '[PASS] %s\n' "$*"; PASS_COUNT=$((PASS_COUNT + 1)); }
fail() { printf '[FAIL] %s\n' "$*"; FAIL_COUNT=$((FAIL_COUNT + 1)); }
warn() { printf '[WARN] %s\n' "$*"; WARN_COUNT=$((WARN_COUNT + 1)); }

usage() {
  cat <<USAGE
Usage: sudo $0 manager|agent

Optional environment overrides:
  EXPECTED_WAZUH_VERSION=4.14.10-1
  EXPECTED_FILEBEAT_VERSION=7.10.2-2   (manager only)
  EXPECTED_MANAGER=192.168.122.178     (agent only)
  EXPECTED_AGENT_ID=001                 (manager only)
  EXPECTED_API_BIND=127.0.0.1           (manager only)

The script is read-only. It does not restart services, edit files,
change firewall rules, or install packages.
USAGE
}

if [[ "$ROLE" != "manager" && "$ROLE" != "agent" ]]; then
  usage
  exit 2
fi

if [[ "$EUID" -ne 0 ]]; then
  echo "[ERROR] Run with sudo/root so service, socket and package state can be checked." >&2
  exit 2
fi

need_command() {
  if command -v "$1" >/dev/null 2>&1; then
    pass "Required command available: $1"
  else
    fail "Required command missing: $1"
  fi
}

package_version() {
  local package="$1" expected="$2" actual
  actual="$(dpkg-query -W -f='${Version}' "$package" 2>/dev/null || true)"
  if [[ -z "$actual" ]]; then
    fail "$package is not installed or dpkg-query failed"
  elif [[ "$actual" == "$expected" ]]; then
    pass "$package version $actual"
  else
    fail "$package version mismatch: expected $expected, found $actual"
  fi
}

service_check() {
  local service="$1" active enabled
  active="$(systemctl is-active "$service" 2>/dev/null || true)"
  enabled="$(systemctl is-enabled "$service" 2>/dev/null || true)"
  if [[ "$active" == "active" && "$enabled" == "enabled" ]]; then
    pass "$service active and enabled"
  else
    fail "$service state: active=$active enabled=$enabled"
  fi
}

hold_check() {
  local package="$1"
  if apt-mark showhold 2>/dev/null | grep -Fxq "$package"; then
    pass "$package is held"
  else
    fail "$package is not held"
  fi
}

wazuh_source_check() {
  local source_file="/etc/apt/sources.list.d/wazuh.list"
  if [[ -f "$source_file" ]] && grep -Fq 'WAZUH-SOC-LAB DISABLED' "$source_file"; then
    pass "Wazuh APT source carries WAZUH-SOC-LAB DISABLED marker"
  else
    fail "Wazuh APT source is missing or disabled marker not found"
  fi
}

listener_check() {
  local label="$1" regex="$2" listeners
  listeners="$(ss -lntH 2>/dev/null || true)"
  if grep -Eq "$regex" <<< "$listeners"; then
    pass "$label listener matches expected bind"
  else
    fail "$label listener missing or bound unexpectedly"
  fi
}

summary() {
  echo
  echo '===== BASELINE SUMMARY ====='
  printf 'Role:  %s\n' "$ROLE"
  printf 'PASS:  %s\n' "$PASS_COUNT"
  printf 'WARN:  %s\n' "$WARN_COUNT"
  printf 'FAIL:  %s\n' "$FAIL_COUNT"
  if (( FAIL_COUNT == 0 )); then
    echo 'RESULT: PASS'
    return 0
  fi
  echo 'RESULT: FAIL'
  return 1
}

for cmd in dpkg-query systemctl apt-mark ss grep pgrep; do
  need_command "$cmd"
done

if [[ "$ROLE" == "manager" ]]; then
  echo '===== WAZUH MANAGER BASELINE ====='
  for pkg in wazuh-manager wazuh-indexer wazuh-dashboard; do
    package_version "$pkg" "$EXPECTED_WAZUH_VERSION"
  done
  package_version filebeat "$EXPECTED_FILEBEAT_VERSION"

  for svc in wazuh-manager wazuh-indexer wazuh-dashboard filebeat; do
    service_check "$svc"
  done

  for pkg in wazuh-manager wazuh-indexer wazuh-dashboard filebeat; do
    hold_check "$pkg"
  done
  wazuh_source_check

  if [[ -x /var/ossec/bin/agent_control ]]; then
    AGENT_INFO="$(/var/ossec/bin/agent_control -i "$EXPECTED_AGENT_ID" 2>&1 || true)"
    if grep -Eq 'Status:[[:space:]]+Active' <<< "$AGENT_INFO"; then
      pass "Wazuh Agent $EXPECTED_AGENT_ID is Active"
    else
      fail "Wazuh Agent $EXPECTED_AGENT_ID is not Active"
      printf '%s\n' "$AGENT_INFO"
    fi
  else
    fail 'agent_control utility missing'
  fi

  # Current lab policy: dashboard is published on 443; agents use 1514/1515;
  # API is loopback-only; Indexer REST/transport remain loopback-only.
  listener_check 'Dashboard TCP/443' '(^|[[:space:]])(0\.0\.0\.0|\[::\]):443([[:space:]]|$)'
  listener_check 'Agent events TCP/1514' '(^|[[:space:]])(0\.0\.0\.0|\[::\]):1514([[:space:]]|$)'
  listener_check 'Agent enrollment TCP/1515' '(^|[[:space:]])(0\.0\.0\.0|\[::\]):1515([[:space:]]|$)'
  listener_check "Wazuh API TCP/55000 on ${EXPECTED_API_BIND}" "${EXPECTED_API_BIND//./\\.}:55000([[:space:]]|$)"
  listener_check 'Indexer TCP/9200 on loopback' '127\.0\.0\.1:9200|\[::ffff:127\.0\.0\.1\]:9200'
  listener_check 'Indexer TCP/9300 on loopback' '127\.0\.0\.1:9300|\[::ffff:127\.0\.0\.1\]:9300'

  if ss -lntH 2>/dev/null | grep -Eq '(0\.0\.0\.0|\[::\]|\*):55000'; then
    fail 'Wazuh API appears to listen on a wildcard interface'
  else
    pass 'Wazuh API has no wildcard listener'
  fi
else
  echo '===== WAZUH AGENT BASELINE ====='
  package_version wazuh-agent "$EXPECTED_WAZUH_VERSION"
  service_check wazuh-agent
  hold_check wazuh-agent
  wazuh_source_check

  if grep -Eq "<address>${EXPECTED_MANAGER//./\\.}</address>" /var/ossec/etc/ossec.conf \
     && grep -Eq '<port>1514</port>' /var/ossec/etc/ossec.conf \
     && grep -Eq '<protocol>tcp</protocol>' /var/ossec/etc/ossec.conf; then
    pass "Agent points to ${EXPECTED_MANAGER}:1514/TCP"
  else
    fail "Agent Manager endpoint does not match ${EXPECTED_MANAGER}:1514/TCP"
  fi

  if command -v nc >/dev/null 2>&1; then
    if nc -z -w3 "$EXPECTED_MANAGER" 1514 >/dev/null 2>&1; then
      pass "TCP connectivity to ${EXPECTED_MANAGER}:1514"
    else
      fail "Cannot connect to ${EXPECTED_MANAGER}:1514"
    fi
  else
    fail 'nc is required for the TCP connectivity check'
  fi

  if grep -Fq '/opt/wazuh-fim-lab/watch' /var/ossec/etc/ossec.conf \
     && grep -Fq 'report_changes="yes">/opt/wazuh-fim-lab/watch</directories>' /var/ossec/etc/ossec.conf; then
    pass 'FIM lab watch path and report_changes are configured'
  else
    fail 'FIM lab watch path/report_changes configuration missing'
  fi

  if grep -Fq '<directories check_all="yes" whodata="yes">/etc</directories>' /var/ossec/etc/ossec.conf; then
    pass 'Whodata is enabled for /etc'
  else
    fail 'Expected /etc Whodata entry missing'
  fi

  if grep -Fxq '    <directories>/etc,/usr/bin,/usr/sbin</directories>' /var/ossec/etc/ossec.conf \
     || grep -Fxq '    <directories>/bin,/sbin,/boot</directories>' /var/ossec/etc/ossec.conf; then
    fail 'Legacy duplicate default Syscheck directory declarations remain'
  else
    pass 'Legacy duplicate default Syscheck directory declarations absent'
  fi

  for proc in wazuh-agentd wazuh-logcollector wazuh-syscheckd wazuh-modulesd wazuh-execd; do
    if pgrep -f -x "/var/ossec/bin/${proc}" >/dev/null 2>&1; then
      pass "$proc process running"
    else
      fail "$proc process not running"
    fi
  done
fi

summary
