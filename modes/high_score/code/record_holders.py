"""MPF's high score mode, safe to add record categories to."""

import asyncio

from mpf.modes.high_score.code.high_score import HighScore


class RecordHolders(HighScore):

    """The high score table plus the records (categories in high_score.yaml).

    MPF throws the whole saved table away if a category in it has fewer
    entries than its defaults, which is how a table saved before a category
    was added ends up. Here missing entries come from the defaults instead.

    MPF also asks again in every category for a player who let the initials
    time out; here they're asked once a game.
    """

    def _validate_data(self, data):
        try:
            for category, defaults in self.config['high_score']['defaults'].items():
                entries = data.setdefault(category, [])
                for default in defaults[len(entries):]:
                    entries.append([next(iter(default.keys())),
                                    next(iter(default.values()))])
        except (AttributeError, TypeError):
            return False                # not a table at all: MPF resets it
        return super()._validate_data(data)

    async def _run(self):
        self._gave_up = set()
        await super()._run()

    async def _ask_player_for_initials(self, player_number, award_label,
                                       value, category_name):
        if player_number in self._gave_up:
            raise asyncio.TimeoutError
        try:
            return await super()._ask_player_for_initials(
                player_number, award_label, value, category_name)
        except asyncio.TimeoutError:
            self._gave_up.add(player_number)
            raise
