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
- Each lock (`multiball_lock_v_lock_locked_ball`) plays BALL 1 / 2 / 3
  LOCKED! on display 1 (`widgets/ball_locked.tscn`, drawn by
  `scripts/ball_locked.gd`, with the ball number as its `ball` token): the
  ball drops into its vault port, the bars shut and the port lights in its
  lock light's colour. Balls 1 and 2 show for 2.5 seconds with how many are
  left; ball 3 shows VAULT MULTIBALL! for 1.5 seconds, and the vault door
  clip (`vault_door_open`) follows it 1.5 seconds after the multiball
  starts. The balls are released straight away.
