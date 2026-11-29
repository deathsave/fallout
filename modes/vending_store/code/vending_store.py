"""Vending machine store: pick an item with the flippers, buy it with start."""

from mpf.core.mode import Mode

# The store's items, in the order the flippers cycle through them:
# (id, name shown on screen, price in caps). PLACEHOLDERS - real items and
# prices to come. Buying one posts vending_purchased_<id>, so what an item
# does goes in YAML (e.g. a variable_player or event_player on that event).
ITEMS = [
    ('item1', 'ITEM 1', 100),
    ('item2', 'ITEM 2', 100),
    ('item3', 'ITEM 3', 100),
]


class VendingStore(Mode):

    """Left/right flipper select the previous/next item, start buys it.

    A purchase takes the price off caps_collected and closes the store.
    Not enough caps keeps the store open. Holding both flippers closes it
    with no purchase (combo switch in vending_store.yaml).
    """

    def mode_start(self, **kwargs):
        del kwargs
        self.selection = 0
        self._show_selection()
        self.add_mode_event_handler('s_left_flipper_active', self._previous)
        self.add_mode_event_handler('s_right_flipper_active', self._next)
        self.add_mode_event_handler('s_start_active', self._buy)
        # start buys here, so it must not add a player to the game too
        self.add_mode_event_handler('player_add_request', self._deny,
                                    priority=1000)

    def _deny(self, **kwargs):
        del kwargs
        return False

    def _previous(self, **kwargs):
        del kwargs
        self.selection = (self.selection - 1) % len(ITEMS)
        self._show_selection()

    def _next(self, **kwargs):
        del kwargs
        self.selection = (self.selection + 1) % len(ITEMS)
        self._show_selection()

    def _show_selection(self):
        player = self.machine.game.player
        _, name, price = ITEMS[self.selection]
        player.vending_item_name = name
        player.vending_item_price = '{} CAPS'.format(price)
        player.vending_item_position = '{} / {}'.format(
            self.selection + 1, len(ITEMS))
        player.vending_message = ''

    def _buy(self, **kwargs):
        del kwargs
        player = self.machine.game.player
        item_id, _, price = ITEMS[self.selection]
        if player.caps_collected < price:
            player.vending_message = 'NOT ENOUGH CAPS'
            self.machine.events.post('vending_purchase_denied', item=item_id)
            return
        player.caps_collected -= price
        self.machine.events.post('vending_purchased_' + item_id)
        self.machine.events.post('vending_purchased', item=item_id,
                                 price=price)
        self.stop()
