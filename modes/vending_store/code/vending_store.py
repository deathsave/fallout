"""Vending machine store: pick an item with the flippers, buy it with start."""

import random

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

# with a GOOD companion everything costs less
GOOD_PERCENT_OFF = 20

# with an EVIL one the player can rob the machine, once a ball: the last entry in the list.
# It comes off ROB_CHANCE of the time and gives one of LOOT (never the extra
# ball); if not, the alarm goes off and the player is fined.
ROB = ('rob', 'ROB THE MACHINE', 0, 'A FREE ITEM, OR A 50 CAP FINE')
ROB_CHANCE = .5
CAIT_ROB_CHANCE = .75       # with Cait along (modes/companions)
ROB_FINE = 50
LOOT = ('nuka_cola', 'stimpak', 'holotape')
# how it went stays up this long, then the store closes
ROB_RESULT_MS = 2000


class VendingStore(Mode):

    """Left/right flipper select the previous/next item, start buys it.

    The line under the price says what the selected item does. A purchase
    takes the price off caps_collected and closes the store. Not enough
    caps, or an item that can't be used right now (_unavailable), keeps the
    store open with the reason in its place. Holding both flippers closes
    it with no purchase (combo switch in vending_store.yaml).

    The companion's side changes the deal: GOOD gets GOOD_PERCENT_OFF, EVIL gets an extra
    entry, ROB (see _rob).
    """

    def mode_start(self, **kwargs):
        del kwargs
        self.selection = 0
        self._loot = None       # stolen, and handed over as the store closes
        self._robbing = False
        self.items = list(ITEMS)
        if self.player.karma == 'EVIL':
            self.items.append(ROB)
        self._show_selection()
        self.add_mode_event_handler('s_left_flipper_active', self._previous)
        self.add_mode_event_handler('s_right_flipper_active', self._next)
        self.add_mode_event_handler('s_start_active', self._buy)
        # start buys here, so it must not add a player to the game too
        self.add_mode_event_handler('player_add_request', self._deny,
                                    priority=1000)
        # before this mode stops for it: nothing to hand over
        self.add_mode_event_handler('ball_will_end', self._drop_loot,
                                    priority=1000)

    def mode_stop(self, **kwargs):
        del kwargs
        self.delay.remove('rob_result')
        if self._loot:
            self.machine.events.post('vending_purchased_' + self._loot)
            self._loot = None

    def _drop_loot(self, **kwargs):
        del kwargs
        self._loot = None

    def _price(self, price):
        """What this player pays for something at price."""
        if self.player.karma == 'GOOD':
            return price * (100 - GOOD_PERCENT_OFF) // 100
        return price

    def _deny(self, **kwargs):
        del kwargs
        return False

    def _previous(self, **kwargs):
        del kwargs
        if self._robbing:
            return
        self.selection = (self.selection - 1) % len(self.items)
        self._show_selection()

    def _next(self, **kwargs):
        del kwargs
        if self._robbing:
            return
        self.selection = (self.selection + 1) % len(self.items)
        self._show_selection()

    def _show_selection(self):
        player = self.machine.game.player
        item_id, name, price, desc = self.items[self.selection]
        player.vending_item_name = name
        if item_id == 'rob':
            player.vending_item_price = (
                '3 IN 4 CHANCE' if player.companion == 'cait'
                else '50/50 CHANCE')
        elif self._price(price) < price:
            player.vending_item_price = '{} CAPS ({}% OFF)'.format(
                self._price(price), GOOD_PERCENT_OFF)
        else:
            player.vending_item_price = '{} CAPS'.format(price)
        player.vending_item_position = '{} / {}'.format(
            self.selection + 1, len(self.items))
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
        if item_id == 'rob':
            if player.vending_robbed:
                return 'THEY ARE WATCHING YOU NOW'
            if not self._loot_choices():
                return 'NOTHING LEFT TO STEAL'
        return None

    def _loot_choices(self):
        return [item for item in LOOT if self._unavailable(item) is None]

    def _rob(self):
        """EVIL tries for a free item. The result shows for ROB_RESULT_MS
        with the ball still held, then the store closes and hands it over,
        so a stolen Nuka-Cola's clock starts with the ball moving."""
        player = self.player
        player.vending_robbed = 1
        self._robbing = True
        if random.random() < (CAIT_ROB_CHANCE if player.companion == 'cait'
                              else ROB_CHANCE):
            self._loot = random.choice(self._loot_choices())
            player.vending_item_name = next(
                name for item, name, *_ in ITEMS if item == self._loot)
            player.vending_item_price = 'STOLEN'
            player.vending_message = 'YOU GOT AWAY WITH IT'
            self.machine.events.post('vending_robbed', item=self._loot)
        else:
            player.caps_collected -= min(ROB_FINE, player.caps_collected)
            player.vending_item_name = 'BUSTED'
            player.vending_item_price = '{} CAP FINE'.format(ROB_FINE)
            player.vending_message = 'THE ALARM WENT OFF'
            self.machine.events.post('vending_rob_failed')
        self.delay.add(ROB_RESULT_MS, self.stop, 'rob_result')

    def _buy(self, **kwargs):
        del kwargs
        if self._robbing:
            return
        player = self.machine.game.player
        item_id, _, price, _ = self.items[self.selection]
        price = self._price(price)
        reason = self._unavailable(item_id)
        if reason is None and player.caps_collected < price:
            reason = 'NOT ENOUGH CAPS'
        if reason:
            player.vending_message = reason
            self.machine.events.post('vending_purchase_denied', item=item_id)
            return
        if item_id == 'rob':
            self._rob()
            return
        player.caps_collected -= price
        self.machine.events.post('vending_purchased_' + item_id)
        self.machine.events.post('vending_purchased', item=item_id,
                                 price=price)
        self.stop()
