Vault Multiball
===============

Configured in base mode (`multiball_locks: v_lock` and
`multiballs: vault_multiball`).

- The vault (`bd_lock`) locks up to 3 balls. Locks are counted physically
  (`physical_only`), so they carry over from ball to ball and player to player.
- The first 2 locked balls are replaced from the trough. The 3rd lock starts
  `vault_multiball`: 3 balls, releasing the vault, with a 10 second shoot
  again.
- The lock is off during any multiball (balls entering the vault are kicked
  back out) and comes back on when it ends.
- The vault lights (`vlock1`-`vlock3`) show one light per locked ball, and
  chase during the multiball.
