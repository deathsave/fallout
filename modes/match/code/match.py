"""End-of-game match: MPF's match mode, with our numbers, odds and timing."""

import asyncio
import random

from mpf.modes.match.code.match import Match

# the number rolls on display 1 this long before it lands, and the result
# stays up this long after
ROLL_SECS = 3
RESULT_SECS = 3
# each NEUTRAL player's 10% off (modes/karma) is up this long, first
NEUTRAL_SECS = 3

NUMBERS = tuple(range(0, 100, 10))     # 00, 10, ... 90


class FalloutMatch(Match):

    """Each player's match number is their score's hundreds digit (x10).

    Every score in this game is a multiple of 50, so MPF's last-two-digits
    number would only ever be 00 or 50; the hundreds digit gives 00-90.
    Each player has match_percentage (the operator setting, 10% to start)
    of a chance to match: with 2 players that's about 19%. MPF's own
    formula makes any 2 different numbers a sure match, so it's replaced.

    First, for each NEUTRAL player whose score lost 10% as the game ended
    (neutral_penalty, modes/karma), neutral_penalty is posted (first,
    player, penalty, score) and display 1 says so for NEUTRAL_SECS.

    Then match_start is posted (match_number0-3, empty for players
    not in the game): display 1 shows the numbers and a rolling one for
    ROLL_SECS. Then match_has_match or match_no_match (winner_number,
    winners, result) lands it, for RESULT_SECS. The cabinet is on free
    play, so a match is the knocker's moment: MATCH - FREE GAME.
    """

    async def _show_neutral_penalties(self) -> None:
        players = self.machine.game.player_list
        first = True
        for player in players:
            if not player['neutral_penalty']:
                continue
            self.machine.events.post(
                'neutral_penalty', first=first,
                player='PLAYER {}'.format(player.number)
                if len(players) > 1 else '',
                penalty='-{:,}'.format(player['neutral_penalty']),
                score='{:,}'.format(player['score']))
            first = False
            await asyncio.sleep(NEUTRAL_SECS)

    def _get_match_numbers(self):
        return [(player.score // 100 % 10) * 10
                for player in self.machine.game.player_list]

    def _get_winner_number(self, match_numbers, match_percentage) -> int:
        chance = 1 - (1 - match_percentage / 100) ** len(match_numbers)
        if random.random() < chance:
            return random.choice(match_numbers)
        return random.choice(sorted(set(NUMBERS) - set(match_numbers)))

    async def _run(self) -> None:
        if not self.machine.game or not self.machine.game.player_list:
            return
        await self._show_neutral_penalties()
        match_percentage = self.machine.settings.get_setting_value(
            "match_percentage")
        match_numbers = self._get_match_numbers()
        winner_number = self._get_winner_number(match_numbers,
                                                match_percentage)
        winners = match_numbers.count(winner_number)
        self.machine.variables.set_machine_var('match_number', winner_number)

        numbers = {}
        for i in range(self.machine.game.max_players):
            numbers['match_number{}'.format(i)] = (
                '{:02d}'.format(match_numbers[i])
                if i < len(match_numbers) else '')
        self.machine.events.post('match_start', **numbers)
        await asyncio.sleep(ROLL_SECS)

        event_args = dict(numbers, winner_number='{:02d}'.format(winner_number),
                          winners=winners,
                          result='MATCH - FREE GAME' if winners else 'NO MATCH')
        await self.machine.events.post_queue_async(
            'match_has_match' if winners else 'match_no_match', **event_args)
        await asyncio.sleep(RESULT_SECS)
