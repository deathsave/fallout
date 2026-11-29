Vending Machine
===============

Caps (`caps_collected`) are the player's money.

Vending
-------

`modes/vending/config/vending.yaml` (priority 110) runs every ball.

- With at least 100 caps the vending insert lights and the `vending_hold` ball
  hold is enabled on the scoop.
- The hold is off during V.A.T.S. (which uses the scoop as a shot) and during
  any multiball (a held ball would stall it), and comes back on afterwards if
  the player still has 100 caps.
- A held ball starts the store.
- Dev keyboard: `g` adds 100 caps (`dev_add_caps`, see `gmc.cfg`). Nothing
  posts it on the cabinet. `config/store_test.yaml` starts players with 100
  caps for testing on the cabinet.

Vending Store
-------------

`modes/vending_store` (priority 300) shows the store on display 1 while the
ball is held. Its code is in `modes/vending_store/code/vending_store.py`.

- Left / right flipper: previous / next item.
- Start: buy the selected item. The price comes off `caps_collected`, the mode
  posts `vending_purchased_<item>` and `vending_purchased`, and the store
  closes. With too few caps the store stays open and shows
  `NOT ENOUGH CAPS`.
- Both flippers held for half a second: close with no purchase.
- When the store closes, the ball is released from the scoop.

Items are in the `ITEMS` list in `vending_store.py`. What an item does goes in
YAML, on its `vending_purchased_<item>` event.

!!! note
    The items and prices are placeholders for now.
