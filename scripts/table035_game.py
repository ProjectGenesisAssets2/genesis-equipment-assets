import pyspiel
def game_for(n):
    return pyspiel.load_game('universal_poker',dict(numPlayers=n,betting='nolimit',
        stack=' '.join(['400']*n),blind='2 1' if n==2 else ' '.join(map(str,[1,2]+[0]*(n-2))),
        numRounds=4,firstPlayer='2 1 1 1' if n==2 else '3 1 1 1',numSuits=4,numRanks=13,
        numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fcpa'))

if __name__=='__main__':
    for n in (3,6,10):
        s=game_for(n).new_initial_state()
        for i in range(8):
            while s.is_chance_node():s.apply_action(s.legal_actions()[0])
            if s.is_terminal():break
            p=s.current_player()
            print('STATE',n,p,s.legal_actions(),s.observation_tensor(p)[n+104:],s.observation_string(p))
            if not i:print('API',dir(s))
            s.apply_action(2 if i==0 else 1)
