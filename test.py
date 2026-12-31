# Logic tests
from tournament import (
    add_team,
    calculate_standings,
    create_final,
    create_groups,
    create_semifinals,
    generate_group_matches,
    get_locked_stages,
    get_match_winner,
    rank_standings,
    record_result,
)


def run_tests():
    """Tests the ten main functions. Receives nothing, returns None,
    and modifies only local test data.
    """
    # add_team
    teams = []
    assert add_team(teams, " T1 ") and teams == ["T1"]
    assert not add_team(teams, "t1") and teams == ["T1"]
    assert not add_team(teams, " ") and teams == ["T1"]
    for number in range(2, 9):
        add_team(teams, "T" + str(number))
    assert not add_team(teams, "T9") and len(teams) == 8

    # create_groups
    groups = create_groups(teams)
    assert groups == [["T1", "T2", "T3", "T4"], ["T5", "T6", "T7", "T8"]]
    assert create_groups(teams[:7]) == []
    assert create_groups(["T1", "t1"] + teams[2:]) == []
    assert create_groups([" "] + teams[1:]) == []

    # generate_group_matches
    matches = generate_group_matches(groups)
    assert len(matches) == 12
    assert matches[0] == [1, "A", "T1", "T2", None, None, None]
    assert matches[11] == [12, "B", "T7", "T8", None, None, None]
    assert generate_group_matches([["T1"], groups[1]]) == []
    assert generate_group_matches([None, groups[1]]) == []
    assert generate_group_matches([groups[0], ["t1", "T6", "T7", "T8"]]) == []

    # get_locked_stages
    assert get_locked_stages(matches) == []
    assert get_locked_stages([[13, "SF"]]) == ["A", "B"]
    assert get_locked_stages([[13, "SF"], [15, "F"]]) == ["A", "B", "SF"]

    # record_result
    assert record_result(matches, 1, 2, 0) and matches[0][4:7] == [2, 0, None]
    assert not record_result(matches, 1, -1, 0) and matches[0][4:7] == [2, 0, None]
    assert not record_result(matches, 99, 1, 0)
    assert not record_result(matches, 1, 1.5, 0)

    # calculate_standings
    table = calculate_standings(groups[0], matches)
    assert table[0] == ["T1", 1, 1, 0, 0, 2, 0, 2, 3]
    assert table[1] == ["T2", 1, 0, 0, 1, 0, 2, -2, 0]
    record_result(matches, 1, 0, 0)
    assert calculate_standings(groups[0], matches)[0] == ["T1", 1, 0, 1, 0, 0, 0, 0, 1]
    assert calculate_standings(["T1"], []) == [["T1", 0, 0, 0, 0, 0, 0, 0, 0]]

    # rank_standings
    a = ["A", 3, 2, 0, 1, 5, 3, 2, 6]
    b = ["B", 3, 2, 0, 1, 7, 5, 2, 6]
    c = ["C", 3, 2, 0, 1, 4, 1, 3, 6]
    d = ["D", 3, 3, 0, 0, 3, 2, 1, 9]
    e = ["E", 3, 2, 0, 1, 7, 5, 2, 6]
    rows = [a, b, c, d, e]
    assert rank_standings(rows) == [d, c, b, e, a] and rows == [a, b, c, d, e]
    assert rank_standings([e, b]) == [e, b]
    assert rank_standings([]) == []

    # create_semifinals
    ranked_a = rank_standings(calculate_standings(groups[0], matches))
    ranked_b = rank_standings(calculate_standings(groups[1], matches))
    assert create_semifinals(matches, ranked_a, ranked_b) == []
    for match in matches:
        record_result(matches, match[0], 1, 0)
    ranked_a = rank_standings(calculate_standings(groups[0], matches))
    ranked_b = rank_standings(calculate_standings(groups[1], matches))
    assert create_semifinals(matches, [], ranked_b) == []
    assert create_semifinals(matches, None, ranked_b) == []
    semifinals = create_semifinals(matches, ranked_a, ranked_b)
    assert semifinals == [[13, "SF", "T1", "T6", None, None, None],
                          [14, "SF", "T5", "T2", None, None, None]]
    matches.extend(semifinals)
    assert not record_result(matches, 1, 0, 3)

    # get_match_winner
    assert get_match_winner(semifinals[0]) is None
    assert get_match_winner([13, "SF", "X", "Y", 0, 2, None]) == "Y"
    assert get_match_winner([13, "SF", "X", "Y", 1, 1, "X"]) == "X"
    assert get_match_winner([1, "A", "X", "Y", 1, 1, None]) is None

    # create_final and knockout result validation
    assert create_final(semifinals) == []
    assert not record_result(matches, 13, 1, 1)
    assert record_result(matches, 13, 1, 1, "T6")
    assert create_final(semifinals) == []
    record_result(matches, 14, 2, 0)
    final = create_final(semifinals)
    assert final == [[15, "F", "T6", "T5", None, None, None]]
    matches.extend(final)
    assert not record_result(matches, 14, 0, 3)
    assert record_result(matches, 15, 2, 0)
    assert get_match_winner(final[0]) == "T6"