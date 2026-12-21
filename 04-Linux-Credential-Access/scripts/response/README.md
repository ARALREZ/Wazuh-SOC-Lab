# Project 04 — Active Response Script

`p04-lock-test-account.sh` is a Wazuh 4.x custom Active Response script designed for the stateless `add` event. It reads the JSON message from STDIN and acts only for rule `100042` when the alert AUID matches the current UID of `p04-labuser`.

## Safety conditions

- The response target is fixed to `p04-labuser`.
- The script refuses a missing/invalid AUID, an unexpected command, a different rule ID, a missing user or a UID below 1000.
- It locks password authentication with `passwd -l`, then expires the account with `usermod --expiredate 1970-01-02`.
- It requires effective `sshd -T` output to report `usepam yes`, so PAM account checks apply to public-key SSH authentication.
- It calls `loginctl terminate-user`, checks for remaining processes and uses a SIGKILL fallback if required.
- It verifies password state `L`, shadow expiry day `1` and zero remaining processes before logging `CONTAINED`.
- It refuses unrelated pre-existing account expiry and does not modify the administrator account.
- It does not run `iptables`, does not disable other accounts and does not unlock automatically.
- Password lock alone is not represented as full containment. The validated implementation also expires the account through PAM and terminates active sessions.
- This is account-level containment, not source-IP blocking or host isolation.

## Live validation (2026-12-21)

- Local mock-based regression: **11/11 PASS, 0 FAIL**.
- Live rule `100042`, Agent `001`, AUID `1008`: confirmed.
- The same valid Ed25519 key authenticated before containment and was rejected by PAM after account expiration.
- An existing SSH session was terminated; no processes remained for UID `1008`.
- Recovery restored password `P`, expiry `never` and successful SSH public-key access.

## Deployment / redeployment checklist

The implementation is deployed and live-validated in the recorded lab. For a future redeployment, first verify the target account, effective `UsePAM yes`, Manager command/response block, script ownership `root:wazuh` and mode `0750`, and successful local regression. Back up the deployed script before replacing it. Do not add a duplicate Manager response block or replace the existing `ossec.conf`.

## Historical setup notes
