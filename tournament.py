# Tournament logic
"""
Tournament logic.

Match row: [id, stage, team_1, team_2, goals_1, goals_2, penalty_winner].
Standings row: [team, P, W, D, L, GF, GA, GD, Pts].
"""


def add_team(teams, team_name):
    """
    Receives a list of teams and a new team name.
    Removes leading and trailing whitespace from the team name.
    Returns True if the team was successfully added.
    Returns False if the name is empty, already exists,
    or the tournament contains eight teams.
    Modifies the teams list only on success.
    """
    team_name = team_name.strip()

    if len(teams) == 8:
        return False

    if team_name == "":
        return False

    for team in teams:
        if team.lower() == team_name.lower():
            return False

    teams.append(team_name)
    return True


def create_groups(teams):
    """Receives eight team names. Returns two groups of four in registration
    order, or [] for invalid names or count. Does not modify teams.
    """
    if type(teams) is not list or len(teams) != 8:
        return []

    seen = []
    for team in teams:
        if type(team) is not str:
            return []
        name = team.strip().lower()
        if name == "" or name in seen:
            return []
        seen.append(name)

    return [teams[:4], teams[4:]]


def generate_group_matches(groups):
    """Receives two groups of four. Returns 12 match rows with consecutive
    IDs, or [] for invalid groups. Does not modify groups.
    """
    if type(groups) is not list or len(groups) != 2:
        return []
    if type(groups[0]) is not list or type(groups[1]) is not list:
        return []
    if len(groups[0]) != 4 or len(groups[1]) != 4:
        return []
    if not create_groups(groups[0] + groups[1]):
        return []

    matches = []
    stages = ["A", "B"]
    for index in range(2):
        group = groups[index]
        # Match each pair once, without reversing the teams.
        for i in range(4):
            for j in range(i + 1, 4):
                matches.append([len(matches) + 1, stages[index], group[i],
                                group[j], None, None, None])
    return matches


def get_locked_stages(matches):
    """Receives match rows. Returns the stage names whose results are locked.
    Does not modify matches.
    """
    locked = []
    for match in matches:
        if match[1] == "F":
            return ["A", "B", "SF"]
        if match[1] == "SF":
            locked = ["A", "B"]
    return locked


def record_result(matches, match_id, goals_1, goals_2, penalty_winner=None):
    """Receives matches, ID, two integer scores and optional penalty winner.
    Returns True if saved, False if invalid or locked.
    Modifies only the selected match on success.
    """
    if type(match_id) is not int or match_id < 1:
        return False
    if (type(goals_1) is not int or type(goals_2) is not int
            or goals_1 < 0 or goals_2 < 0):
        return False

    locked = get_locked_stages(matches)
    for match in matches:
        if match[0] == match_id:
            if match[1] in locked:
                return False
            if match[1] in ["SF", "F"] and goals_1 == goals_2:
                if penalty_winner not in [match[2], match[3]]:
                    return False
            else:
                penalty_winner = None

            match[4] = goals_1
            match[5] = goals_2
            match[6] = penalty_winner
            return True
    return False


def calculate_standings(group_teams, matches):
    """Receives group team names and match rows. Returns unsorted standings
    for played group matches. Does not modify either input.
    """
    standings = []
    for team in group_teams:
        row = [team, 0, 0, 0, 0, 0, 0, 0, 0]
        for match in matches:
            if match[1] not in ["A", "B"] or match[4] is None or match[5] is None:
                continue
            if match[2] == team and match[3] in group_teams:
                goals_for = match[4]
                goals_against = match[5]
            elif match[3] == team and match[2] in group_teams:
                goals_for = match[5]
                goals_against = match[4]
            else:
                continue

            row[1] += 1               # Played
            row[5] += goals_for       # GF
            row[6] += goals_against   # GA
            if goals_for > goals_against:
                row[2] += 1
                row[8] += 3
            elif goals_for == goals_against:
                row[3] += 1
                row[8] += 1
            else:
                row[4] += 1
        row[7] = row[5] - row[6]      # Goal difference
        standings.append(row)
    return standings


def rank_standings(standings):
    """Rank by points, then goal difference, then goals scored.
    Receives: standings rows in registration order.
    Returns: a new ranked list, preserving registration order on full ties.
    Modifies: nothing.
    """
    ranked = standings.copy()

    # Insertion Sort: move earlier rows down while the current team ranks higher.
    for i in range(1, len(ranked)):
        current = ranked[i]
        j = i - 1

        while j >= 0:
            previous = ranked[j]

            # Compare points, then goal difference, then goals for.
            if current[8] != previous[8]:
                better = current[8] > previous[8]
            elif current[7] != previous[7]:
                better = current[7] > previous[7]
            else:
                better = current[5] > previous[5]

            if not better:
                break

            ranked[j + 1] = previous
            j -= 1

        ranked[j + 1] = current

    return ranked


def create_semifinals(group_matches, ranked_a, ranked_b):
    """Receives the group matches and two ranked standings tables (four rows
    each). Returns matches 13 and 14, or [] if the group stage is incomplete
    or the tables are not ready. Does not modify inputs.
    """
    if not group_matches or not ranked_a or not ranked_b:
        return []
    if len(group_matches) != 12 or len(ranked_a) != 4 or len(ranked_b) != 4:
        return []
    for table in [ranked_a, ranked_b]:
        for row in table:
            if type(row) is not list or len(row) != 9:
                return []
    for match in group_matches:
        if match[1] not in ["A", "B"] or match[4] is None or match[5] is None:
            return []
    return [
        [13, "SF", ranked_a[0][0], ranked_b[1][0], None, None, None],
        [14, "SF", ranked_b[0][0], ranked_a[1][0], None, None, None]
    ]


def get_match_winner(match):
    """Receives a match row. Returns the winner's name, or None for an
    unplayed match or unresolved draw. Does not modify match.
    """
    goals_1 = match[4]
    goals_2 = match[5]
    if goals_1 is None or goals_2 is None:
        return None
    if goals_1 > goals_2:
        return match[2]
    if goals_2 > goals_1:
        return match[3]
    if match[1] in ["SF", "F"] and match[6] in [match[2], match[3]]:
        return match[6]
    return None


def create_final(semifinals):
    """Receives the two semi-final rows, in match-ID order.
    Returns a list containing final match 15, or [] if not ready.
    Does not modify semifinals.
    """
    if not semifinals or len(semifinals) != 2:
        return []
    if semifinals[0][1] != "SF" or semifinals[1][1] != "SF":
        return []
    winner_1 = get_match_winner(semifinals[0])
    winner_2 = get_match_winner(semifinals[1])
    if winner_1 is None or winner_2 is None or winner_1 == winner_2:
        return []
    return [[15, "F", winner_1, winner_2, None, None, None]]