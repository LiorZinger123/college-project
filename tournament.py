"""Tournament logic.

A match is a row: [id, stage, team_1, team_2, goals_1, goals_2, penalty_winner]
A standings row:  [team, P, W, D, L, GF, GA, GD, Pts]
"""


def add_team(teams, team_name):
    """Add a team to the list.
    Receives: list of team names, new name.
    Returns: True if added; False if empty, duplicate or list is full.
    Modifies: teams.
    """
    team_name = team_name.strip()
    if len(teams) >= 8 or not team_name:
        return False
    if any(team.lower() == team_name.lower() for team in teams):
        return False
    teams.append(team_name)
    return True


def create_groups(teams):
    """Split eight teams into two groups of four, by registration order.
    Receives: list of team names.
    Returns: [group_a, group_b], or [] if there are not 8 different teams.
    Modifies: nothing.
    """
    if len(teams) != 8 or len(set(teams)) != 8:
        return []
    return [teams[:4], teams[4:]]


def generate_group_matches(groups):
    """Create all round-robin group matches.
    Receives: two groups of four teams.
    Returns: list of 12 unplayed match rows, or [] for invalid groups.
    Modifies: nothing.
    """
    if len(groups) != 2 or any(len(group) != 4 for group in groups):
        return []
    if len(set(groups[0] + groups[1])) != 8:
        return []

    matches = []
    match_id = 1
    for group_index, group in enumerate(groups):
        stage = chr(ord("A") + group_index)
        for home in range(len(group)):
            for away in range(home + 1, len(group)):
                matches.append([match_id, stage, group[home], group[away],
                                None, None, None])
                match_id += 1
    return matches


def get_locked_stages(matches):
    """Find the stages whose results can no longer change.
    Receives: match list.
    Returns: list of locked stage names.
    Modifies: nothing.
    """
    locked = []
    if any(match[1] == "SF" for match in matches):
        locked.extend(["A", "B"])
    if any(match[1] == "F" for match in matches):
        locked.append("SF")
    return locked


def record_result(matches, match_id, goals_1, goals_2, penalty_winner=None):
    """Save a match result.
    Receives: match list, match ID, two non-negative integers, and a
              penalty winner (required only for a knockout draw).
    Returns: True if saved; False for invalid input or a locked stage.
    Modifies: the selected match row.
    """
    if (type(goals_1) is not int or goals_1 < 0
            or type(goals_2) is not int or goals_2 < 0):
        return False

    selected = None
    for match in matches:
        if match[0] == match_id:
            selected = match
            break
    if selected is None or selected[1] in get_locked_stages(matches):
        return False

    if selected[1] in ("SF", "F") and goals_1 == goals_2:
        if penalty_winner not in (selected[2], selected[3]):
            return False
    else:
        penalty_winner = None

    selected[4] = goals_1
    selected[5] = goals_2
    selected[6] = penalty_winner
    return True


def calculate_standings(group_teams, matches):
    """Calculate statistics from played group matches between these teams.
    Receives: list of team names, match list.
    Returns: unsorted standings rows.
    Modifies: nothing.
    """
    standings = [[team, 0, 0, 0, 0, 0, 0, 0, 0] for team in group_teams]

    for match in matches:
        if match[1] not in ("A", "B") or match[4] is None or match[5] is None:
            continue

        home = None
        away = None
        for row in standings:
            if row[0] == match[2]:
                home = row
            elif row[0] == match[3]:
                away = row
        if home is None or away is None:
            continue

        goals_1, goals_2 = match[4], match[5]
        home[1] += 1
        away[1] += 1
        home[5] += goals_1
        away[5] += goals_2
        home[6] += goals_2
        away[6] += goals_1

        if goals_1 > goals_2:
            home[2] += 1
            home[8] += 3
            away[4] += 1
        elif goals_2 > goals_1:
            away[2] += 1
            away[8] += 3
            home[4] += 1
        else:
            home[3] += 1
            away[3] += 1
            home[8] += 1
            away[8] += 1

    for row in standings:
        row[7] = row[5] - row[6]
    return standings


def rank_standings(standings):
    """Sort by points, then goal difference, then goals scored.
    Receives: standings rows.
    Returns: a new sorted list.
    Modifies: nothing.
    """
    def sort_key(row):
        return -row[8], -row[7], -row[5]

    return sorted(standings, key=sort_key)


def get_group_standings(group_teams, matches):
    """Rank a group, breaking full ties by the matches between tied teams.
    Receives: list of team names, match list.
    Returns: ranked standings rows. Teams still tied keep registration order.
    Modifies: nothing.
    """
    standings = calculate_standings(group_teams, matches)

    def sort_key(row):
        tied = [other[0] for other in standings
                if (other[8], other[7], other[5]) == (row[8], row[7], row[5])]
        head_to_head = 0
        for mini_row in calculate_standings(tied, matches):
            if mini_row[0] == row[0]:
                head_to_head = mini_row[8]
        return -row[8], -row[7], -row[5], -head_to_head

    return sorted(standings, key=sort_key)


def display_standings(standings):
    """Print a standings table.
    Receives: ranked standings rows.
    Returns: None.
    Modifies: nothing (prints only).
    """
    width = max([len("Team")] + [len(row[0]) for row in standings])
    header = "Pos".rjust(3) + "  " + "Team".ljust(width)
    for column in ["P", "W", "D", "L", "GF", "GA", "GD", "Pts"]:
        header += " " + column.rjust(4)
    print(header)
    print("-" * len(header))

    for index, row in enumerate(standings, 1):
        line = str(index).rjust(3) + "  " + row[0].ljust(width)
        for value in row[1:]:
            line += " " + str(value).rjust(4)
        print(line)


def simulate_result(matches, groups, match_id, goals_1, goals_2):
    """Calculate both tables for a hypothetical group result.
    Receives: match list, groups, group match ID, two non-negative integers.
    Returns: two ranked tables, or None for invalid input.
    Modifies: nothing (works on a copy).
    """
    if (type(goals_1) is not int or goals_1 < 0
            or type(goals_2) is not int or goals_2 < 0):
        return None

    simulated = [match.copy() for match in matches]
    selected = None
    for match in simulated:
        if match[0] == match_id:
            selected = match
            break
    if selected is None or selected[1] not in ("A", "B"):
        return None

    selected[4] = goals_1
    selected[5] = goals_2
    return [get_group_standings(group, simulated) for group in groups]


def create_semifinals(matches, groups):
    """Build cross-group semi-finals (A1-B2, B1-A2).
    Receives: match list, groups.
    Returns: two match rows, or [] if group stage is unfinished
             or knockout matches already exist.
    Modifies: nothing.
    """
    group_matches = [match for match in matches if match[1] in ("A", "B")]
    if (len(groups) != 2
            or len(group_matches) != 12
            or any(match[4] is None or match[5] is None
                   for match in group_matches)
            or any(match[1] in ("SF", "F") for match in matches)):
        return []

    ranked_a = get_group_standings(groups[0], matches)
    ranked_b = get_group_standings(groups[1], matches)
    next_id = max(match[0] for match in matches) + 1
    return [
        [next_id, "SF", ranked_a[0][0], ranked_b[1][0], None, None, None],
        [next_id + 1, "SF", ranked_b[0][0], ranked_a[1][0], None, None, None]
    ]


def get_match_winner(match):
    """Find the winner of a match.
    Receives: match row.
    Returns: team name, or None if unplayed or drawn without penalties.
    Modifies: nothing.
    """
    goals_1, goals_2 = match[4], match[5]
    if goals_1 is None or goals_2 is None:
        return None
    if goals_1 > goals_2:
        return match[2]
    if goals_2 > goals_1:
        return match[3]
    if match[6] in (match[2], match[3]):
        return match[6]
    return None


def create_final(semifinals):
    """Create the final from two finished semi-finals.
    Receives: list of two semi-final rows.
    Returns: a list with the final row, or [] if winners are unknown.
    Modifies: nothing.
    """
    if (len(semifinals) != 2
            or any(match[1] != "SF" or get_match_winner(match) is None
                   for match in semifinals)):
        return []

    next_id = max(match[0] for match in semifinals) + 1
    return [[next_id, "F", get_match_winner(semifinals[0]),
             get_match_winner(semifinals[1]), None, None, None]]


def tests_run():
    """Run all assert tests.
    Receives: nothing. Returns: None (raises AssertionError on failure).
    Modifies: only local test data.
    """
    # add_team
    teams = []
    assert add_team(teams, " T1 ") and teams == ["T1"]
    assert not add_team(teams, "t1")
    assert not add_team(teams, "   ")
    for number in range(2, 9):
        add_team(teams, "T" + str(number))
    assert not add_team(teams, "T9")

    # create_groups
    groups = create_groups(teams)
    assert groups[0] == ["T1", "T2", "T3", "T4"]
    assert groups[1] == ["T5", "T6", "T7", "T8"]
    assert create_groups(teams[:7]) == []

    # generate_group_matches
    matches = generate_group_matches(groups)
    assert len(matches) == 12
    assert matches[0] == [1, "A", "T1", "T2", None, None, None]
    assert generate_group_matches([]) == []

    # get_locked_stages
    assert get_locked_stages(matches) == []
    assert get_locked_stages([[13, "SF"]]) == ["A", "B"]
    assert get_locked_stages([[13, "SF"], [15, "F"]]) == ["A", "B", "SF"]

    # record_result
    assert not record_result(matches, 1, -1, 0)
    assert not record_result(matches, 99, 1, 0)
    assert record_result(matches, 1, 2, 0)
    assert matches[0][4:] == [2, 0, None]

    # calculate_standings
    table = calculate_standings(groups[0], matches)
    assert table[0] == ["T1", 1, 1, 0, 0, 2, 0, 2, 3]
    assert table[1] == ["T2", 1, 0, 0, 1, 0, 2, -2, 0]
    assert table[2] == ["T3", 0, 0, 0, 0, 0, 0, 0, 0]

    # rank_standings
    assert rank_standings(table)[0][0] == "T1"
    assert rank_standings(table)[-1][0] == "T2"
    assert rank_standings([]) == []

    # get_group_standings (head-to-head: Y beat X, all else equal)
    tie = [[1, "A", "X", "Y", 0, 1, None],
           [2, "A", "X", "Z", 1, 0, None],
           [3, "A", "Y", "W", 0, 1, None]]
    ranked = get_group_standings(["X", "Y", "Z", "W"], tie)
    assert [row[0] for row in ranked].index("Y") < [
        row[0] for row in ranked].index("X")
    assert len(ranked) == 4
    assert get_group_standings(["X", "Y"], [])[0][0] == "X"

    # simulate_result
    result = simulate_result(matches, groups, 2, 5, 0)
    assert result is not None
    assert result[0][0][0] == "T1"
    assert matches[1][4] is None
    assert simulate_result(matches, groups, 99, 1, 0) is None

    # create_semifinals
    assert create_semifinals(matches, groups) == []
    for match in matches:
        record_result(matches, match[0], 1, 0)
    semifinals = create_semifinals(matches, groups)
    assert [row[2:4] for row in semifinals] == [["T1", "T6"], ["T5", "T2"]]
    matches.extend(semifinals)
    assert create_semifinals(matches, groups) == []
    assert not record_result(matches, 1, 0, 3)

    # get_match_winner
    assert get_match_winner(semifinals[0]) is None
    assert get_match_winner([1, "SF", "X", "Y", 0, 2, None]) == "Y"
    assert get_match_winner([1, "SF", "X", "Y", 1, 1, "X"]) == "X"

    # create_final
    assert create_final(semifinals) == []
    assert not record_result(matches, 13, 1, 1)
    record_result(matches, 13, 1, 1, "T6")
    record_result(matches, 14, 2, 0)
    assert create_final(semifinals)[0][1:4] == ["F", "T6", "T5"]
    assert create_final([]) == []
