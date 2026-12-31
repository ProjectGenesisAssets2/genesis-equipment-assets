"""Full-game bridge with the same fitted model as in OpenSpiel."""
from final_fullgame_adapter import Candidate
from value_arms import ARMS


def make(arm, name):
    if arm == '076':
        return Candidate('076', name)
    player = Candidate('final', name)
    player.bot = ARMS[arm](2, name)
    return player
