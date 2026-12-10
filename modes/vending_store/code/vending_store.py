"""Vending machine store: pick an item with the flippers, buy it with start."""

from mpf.core.mode import Mode

# The store's items, in the order the flippers cycle through them:
# (id, name shown on screen, price in caps, what it does). Buying one
# posts vending_purchased_<id>; what an item does is in YAML on that event
# (modes/vending: Nuka-Cola and the stimpak; modes/base: the extra ball;
# modes/quests: the holotape).
ITEMS = [
    ('nuka_cola', 'NUKA-COLA', 100, 'DOUBLE SCORING FOR 30 SECONDS'),
    ('stimpak', 'STIMPAK', 100, 'SAVES YOUR NEXT DRAIN'),
    ('holotape', 'HOLOTAPE', 150, 'LIGHTS THE NEXT QUEST'),
    ('extra_ball', 'EXTRA BALL', 300, 'ONE MORE BALL - ONE PER GAME'),
]


class VendingStore(Mode):

    """Left/right flipper select the previous/next item, start buys it.

    The line under the price says what the selected item does. A purchase
    takes the price off caps_collected and closes the store. Not enough
    caps, or an item that can't be used right now (_unavailable), keeps the
    store open with the reason in its place. Holding both flippers closes
    it with no purchase (combo switch in vending_store.yaml).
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
        _, name, price, desc = ITEMS[self.selection]
        player.vending_item_name = name
        player.vending_item_price = '{} CAPS'.format(price)
        player.vending_item_position = '{} / {}'.format(
            self.selection + 1, len(ITEMS))
        player.vending_message = desc

    def _unavailable(self, item_id):
        """Why this item can't be bought right now, or None."""
        player = self.machine.game.player
        if item_id == 'nuka_cola' and player.nuka_time > 0:
            return 'STILL DRINKING ONE'
        if (item_id == 'stimpak'
                and self.machine.ball_saves['bought_stimpak'].enabled):
            return 'YOU ALREADY HAVE ONE'
        if item_id == 'holotape' and (player.quest_lit
                                      or player.quest_running):
            return 'A QUEST IS ALREADY LIT'
        if (item_id == 'extra_ball'
                and not self.machine.extra_balls['eb_store'].is_ok_to_award()):
            return 'SOLD OUT'
        return None

    def _buy(self, **kwargs):
        del kwargs
        player = self.machine.game.player
        item_id, _, price, _ = ITEMS[self.selection]
        reason = self._unavailable(item_id)
        if reason is None and player.caps_collected < price:
            reason = 'NOT ENOUGH CAPS'
        if reason:
            player.vending_message = reason
            self.machine.events.post('vending_purchase_denied', item=item_id)
            return
        player.caps_collected -= price
        self.machine.events.post('vending_purchased_' + item_id)
        self.machine.events.post('vending_purchased', item=item_id,
                                 price=price)
        self.stop()
