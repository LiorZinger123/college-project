from tabulate import tabulate


def create_team():
    return {
        'played': 0,
        'won': 0,
        'drawn': 0,
        'lost': 0,
        'goals_for': 0,
        'goals_against': 0,
        'points': 0
    }


def calculate_standings(games: list[dict], group_id: str, group_teams: list[str]) -> dict:
    standings = {team: create_team() for team in group_teams}

    games = [
        game for game in games
        if game.get('group_id') == group_id
        and game.get('status') == 'finished'
    ]

    for game in games:
        home = standings[game['home_team']]
        away = standings[game['away_team']]

        home['played'] += 1
        away['played'] += 1

        home['goals_for'] += game['home_score']
        away['goals_for'] += game['away_score']

        home['goals_against'] += game['away_score']
        away['goals_against'] += game['home_score']

        if game['home_score'] > game['away_score']:
            home['points'] += 3
            home['won'] += 1
            away['lost'] += 1
        elif game['away_score'] > game['home_score']:
            away['points'] += 3
            away['won'] += 1
            home['lost'] += 1
        else:
            home['points'] += 1
            home['drawn'] += 1
            away['points'] += 1
            away['drawn'] += 1

    for team in standings.values():
        team['goal_difference'] = team['goals_for'] - team['goals_against']

    return standings


def rank_standings(standings: dict) -> list:
    ranked = list(standings.items())

    ranked.sort(
        key=lambda item: (
            -item[1]['points'],
            -item[1]['goal_difference'],
            -item[1]['goals_for']
        )
    )

    return ranked


def get_group_standings(games: list[dict], group_id: str, group_teams: list[str]) -> list:
    standings = calculate_standings(games, group_id, group_teams)
    return rank_standings(standings)


def display_standings(standings: list):
    headers = ['#', 'Team', 'P', 'W', 'D', 'L', 'Pts', 'GF', 'GA', 'GD']

    rows = [
        [
            i,
            team,
            stats['played'],
            stats['won'],
            stats['drawn'],
            stats['lost'],
            stats['points'],
            stats['goals_for'],
            stats['goals_against'],
            stats['goal_difference']
        ]
        for i, (team, stats) in enumerate(standings, 1)
    ]

    print(tabulate(rows, headers=headers, tablefmt='grid'))


def show_group_standings(games: list[dict], group_id: str, group_teams: list[str]):
    ranked_standings = get_group_standings(games, group_id, group_teams)
    display_standings(ranked_standings)


def create_semifinals(games: list[dict], group_teams: list[list[str]]) -> list[dict]:
    if any(game['status'] != 'finished' for game in group_games):
        return []

    ranked_a = get_group_standings(games, 'A', group_teams[0])
    ranked_b = get_group_standings(games, 'B', group_teams[1])

    return [
        {
            'home_team': ranked_a[0][0],
            'away_team': ranked_b[1][0],
            'home_score': None,
            'away_score': None,
            'home_penalties': None,
            'away_penalties': None,
            'status': 'scheduled'
        },
        {
            'home_team': ranked_b[0][0],
            'away_team': ranked_a[1][0],
            'home_score': None,
            'away_score': None,
            'home_penalties': None,
            'away_penalties': None,
            'status': 'scheduled'
        }
    ]


def get_match_winner(game: dict) -> str | None:
    if game.get('status') != 'finished':
        return None

    home_score = game.get('home_score')
    away_score = game.get('away_score')

    if home_score is None or away_score is None:
        return None

    if home_score > away_score:
        return game['home_team']

    if away_score > home_score:
        return game['away_team']

    home_penalties = game.get('home_penalties')
    away_penalties = game.get('away_penalties')

    if home_penalties is not None and away_penalties is not None:
        if home_penalties > away_penalties:
            return game['home_team']

        if away_penalties > home_penalties:
            return game['away_team']

    return None


def create_final(semifinals: list[dict]) -> list[dict]:
    if len(semifinals) != 2 or any(game['status'] != 'finished' for game in semifinals):
        return []

    winners = [get_match_winner(game) for game in semifinals]

    if None in winners:
        return []

    return [
        {
            'home_team': winners[0],
            'away_team': winners[1],
            'home_score': None,
            'away_score': None,
            'home_penalties': None,
            'away_penalties': None,
            'status': 'scheduled'
        }
    ]


#test
group_a_teams = [
    'Maccabi Tel Aviv',
    'Hapoel Beer Sheva',
    'Maccabi Haifa',
    'Beitar Jerusalem'
]

group_b_teams = [
    'Liverpool',
    'Arsenal',
    'Manchester City',
    'Chelsea'
]

group_games = [
    # Group A
    {
        'group_id': 'A',
        'home_team': 'Maccabi Tel Aviv',
        'away_team': 'Hapoel Beer Sheva',
        'home_score': 2,
        'away_score': 1,
        'status': 'finished'
    },
    {
        'group_id': 'A',
        'home_team': 'Maccabi Haifa',
        'away_team': 'Beitar Jerusalem',
        'home_score': 0,
        'away_score': 0,
        'status': 'finished'
    },
    {
        'group_id': 'A',
        'home_team': 'Maccabi Tel Aviv',
        'away_team': 'Maccabi Haifa',
        'home_score': 1,
        'away_score': 2,
        'status': 'finished'
    },
    {
        'group_id': 'A',
        'home_team': 'Hapoel Beer Sheva',
        'away_team': 'Beitar Jerusalem',
        'home_score': 3,
        'away_score': 1,
        'status': 'finished'
    },
    {
        'group_id': 'A',
        'home_team': 'Maccabi Tel Aviv',
        'away_team': 'Beitar Jerusalem',
        'home_score': None,
        'away_score': None,
        'status': 'scheduled'
    },
    {
        'group_id': 'A',
        'home_team': 'Hapoel Beer Sheva',
        'away_team': 'Maccabi Haifa',
        'home_score': None,
        'away_score': None,
        'status': 'scheduled'
    },

    # Group B
    {
        'group_id': 'B',
        'home_team': 'Liverpool',
        'away_team': 'Arsenal',
        'home_score': 2,
        'away_score': 2,
        'status': 'finished'
    },
    {
        'group_id': 'B',
        'home_team': 'Manchester City',
        'away_team': 'Chelsea',
        'home_score': 3,
        'away_score': 0,
        'status': 'finished'
    },
    {
        'group_id': 'B',
        'home_team': 'Liverpool',
        'away_team': 'Manchester City',
        'home_score': 1,
        'away_score': 2,
        'status': 'finished'
    },
    {
        'group_id': 'B',
        'home_team': 'Arsenal',
        'away_team': 'Chelsea',
        'home_score': 1,
        'away_score': 0,
        'status': 'finished'
    },
    {
        'group_id': 'B',
        'home_team': 'Liverpool',
        'away_team': 'Chelsea',
        'home_score': None,
        'away_score': None,
        'status': 'scheduled'
    },
    {
        'group_id': 'B',
        'home_team': 'Arsenal',
        'away_team': 'Manchester City',
        'home_score': None,
        'away_score': None,
        'status': 'scheduled'
    }
]

def run_tournament_demo():
    # 1. Enter group stage results

    group_results = {
        ('A', 'Maccabi Tel Aviv', 'Hapoel Beer Sheva'): (2, 0),
        ('A', 'Maccabi Tel Aviv', 'Maccabi Haifa'): (1, 1),
        ('A', 'Maccabi Tel Aviv', 'Beitar Jerusalem'): (0, 1),
        ('A', 'Hapoel Beer Sheva', 'Maccabi Haifa'): (0, 2),
        ('A', 'Hapoel Beer Sheva', 'Beitar Jerusalem'): (1, 1),
        ('A', 'Maccabi Haifa', 'Beitar Jerusalem'): (2, 0),

        ('B', 'Liverpool', 'Arsenal'): (1, 1),
        ('B', 'Liverpool', 'Manchester City'): (0, 2),
        ('B', 'Liverpool', 'Chelsea'): (2, 0),
        ('B', 'Arsenal', 'Manchester City'): (0, 1),
        ('B', 'Arsenal', 'Chelsea'): (2, 0),
        ('B', 'Manchester City', 'Chelsea'): (3, 1)
    }

    for game in group_games:
        result = group_results[
            (game['group_id'], game['home_team'], game['away_team'])
        ]

        game['home_score'] = result[0]
        game['away_score'] = result[1]
        game['status'] = 'finished'

    print('\n========== GROUP STAGE ==========')

    # 2. Display group standings

    standings_a = get_group_standings(group_games, 'A', group_a_teams)
    standings_b = get_group_standings(group_games, 'B', group_b_teams)

    print('\nGroup A')
    display_standings(standings_a)

    print('\nGroup B')
    display_standings(standings_b)

    # 3. Create semifinals

    print('\n========== SEMIFINALS ==========')

    semifinals = create_semifinals(
        group_games,
        [group_a_teams, group_b_teams]
    )

    for i, game in enumerate(semifinals, 1):
        print(f"Semifinal {i}: {game['home_team']} vs {game['away_team']}")

    # 4. Enter semifinal results

    semifinals[0].update({
        'home_score': 2,
        'away_score': 1,
        'status': 'finished'
    })

    semifinals[1].update({
        'home_score': 1,
        'away_score': 1,
        'home_penalties': 3,
        'away_penalties': 4,
        'status': 'finished'
    })

    # 5. Create final

    print('\n========== FINAL ==========')

    final = create_final(semifinals)

    for game in final:
        print(f"Final: {game['home_team']} vs {game['away_team']}")

    # 6. Enter final result

    final[0].update({
        'home_score': 2,
        'away_score': 0,
        'status': 'finished'
    })

    winner = get_match_winner(final[0])

    print('\n========== TOURNAMENT WINNER ==========')
    print(f'Champion: {winner}')

run_tournament_demo()
