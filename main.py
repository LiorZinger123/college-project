"""Project: Tournament Manager
Students: <שם 1>, <שם 2>
Run: python main.py   (keep tournament.py in the same folder)
Environment: <Google Colab / Visual Studio Code>, Python 3
"""

from tournament import (
    add_team,
    create_final,
    create_groups,
    create_semifinals,
    display_standings,
    generate_group_matches,
    get_group_standings,
    get_locked_stages,
    get_match_winner,
    record_result,
    simulate_result,
    tests_run,
)


def display_menu(teams):
    """Print the main menu. Receives: team list. Returns: None."""
    print("\n============================================")
    print("         TOURNAMENT MANAGER")
    print("============================================")
    print("Teams registered: " + str(len(teams)) + "/8")
    print("--------------------------------------------")
    print("1. Add team")
    print("2. Create groups and matches")
    print("3. Display group matches")
    print("4. Record / edit result")
    print("5. Display group standings")
    print("6. Simulate result (What If)")
    print("7. Create semi-finals")
    print("8. Create final")
    print("9. Display knockout stage / champion")
    print("0. Exit")
    print("--------------------------------------------")


def read_int(prompt):
    """Ask until valid. Returns: non-negative int, or None if M was entered."""
    while True:
        value = input(prompt).strip()
        if value.upper() == "M":
            print("Operation cancelled.")
            return None
        if value.isdecimal():
            try:
                return int(value)
            except ValueError:
                pass
        print("Error: Enter a non-negative integer. Try again.")


def display_matches(matches):
    """Print match rows and how many were played. Returns: None."""
    print("\nMATCH LIST")
    print("--------------------------------------------")
    played = 0

    for match in matches:
        if match[4] is None or match[5] is None:
            score = "Not played"
        else:
            played += 1
            score = str(match[4]) + " - " + str(match[5])
            if match[6] is not None:
                score += " (Penalty winner: " + match[6] + ")"
        print(
            "#" + str(match[0]).zfill(2)
            + " [" + match[1] + "] "
            + match[2] + " vs " + match[3] + " | " + score
        )

    print("Matches played: " + str(played) + "/" + str(len(matches)))


def read_match(matches, locked_stages):
    """Ask for an unlocked match ID. Returns: match row, or None on cancel."""
    while True:
        match_id = read_int("Enter match ID: ")
        if match_id is None:
            return None

        selected_match = None
        for match in matches:
            if match[0] == match_id:
                selected_match = match
                break

        if selected_match is None:
            print("Error: Match ID does not exist. Try again.")
        elif selected_match[1] in locked_stages:
            print("Error: This stage is locked. Choose another match or enter M.")
        else:
            return selected_match


def read_score(match):
    """Ask for both scores. Returns: [goals_1, goals_2], or None on cancel."""
    goals_1 = read_int("Enter goals for " + match[2] + ": ")
    if goals_1 is None:
        return None

    goals_2 = read_int("Enter goals for " + match[3] + ": ")
    if goals_2 is None:
        return None

    return [goals_1, goals_2]


def get_group_matches(matches):
    """Receives: match list. Returns: only the group-stage matches."""
    return [match for match in matches if match[1] in ("A", "B")]


def handle_add_team(teams):
    """Read a team name and register it. Modifies: teams."""
    if len(teams) == 8:
        print("Registration closed: 8 teams already registered.")
        return

    print("Enter M to return to the main menu.")
    while True:
        team_name = input("Enter team name: ").strip()
        if team_name.upper() == "M":
            print("Operation cancelled.")
            return

        if add_team(teams, team_name):
            print("Team added: " + team_name)
            print("Registered: " + str(len(teams)) + "/8")
            return
        if not team_name:
            print("Error: Team name cannot be empty. Try again.")
        else:
            print("Error: Team already exists. Try another name.")


def handle_create_groups(teams, groups, matches):
    """Create groups and matches once. Modifies: groups, matches."""
    if groups or matches:
        print("Error: Groups and matches have already been created.")
        return
    if len(teams) != 8:
        print("Error: Exactly 8 teams must be registered first.")
        return

    new_groups = create_groups(teams)
    new_matches = generate_group_matches(new_groups)
    if not new_groups or len(new_matches) != 12:
        print("Error: Could not create groups and all 12 group matches.")
        return

    groups.extend(new_groups)
    matches.extend(new_matches)
    print("\nGroups and matches created successfully.")
    print("Group A: " + ", ".join(groups[0]))
    print("Group B: " + ", ".join(groups[1]))
    print("Group matches created: " + str(len(matches)))


def handle_display_group_matches(matches):
    """Show the group-stage matches. Modifies: nothing."""
    group_matches = get_group_matches(matches)
    if not group_matches:
        print("Error: Create groups and matches first.")
        return
    display_matches(group_matches)


def handle_record_result(matches):
    """Read a result and save it. Modifies: the chosen match."""
    if not matches:
        print("Error: Create groups and matches first.")
        return

    display_matches(matches)
    print("Enter M to return to the main menu.")
    selected_match = read_match(matches, get_locked_stages(matches))
    if selected_match is None:
        return

    score = read_score(selected_match)
    if score is None:
        return

    goals_1, goals_2 = score
    penalty_winner = None
    if selected_match[1] in ("SF", "F") and goals_1 == goals_2:
        print("Knockout draw: Select the penalty winner.")
        print("1. " + selected_match[2])
        print("2. " + selected_match[3])

        while True:
            penalty_choice = read_int("Penalty winner (1 or 2): ")
            if penalty_choice is None:
                return
            if penalty_choice == 1:
                penalty_winner = selected_match[2]
                break
            if penalty_choice == 2:
                penalty_winner = selected_match[3]
                break
            print("Error: Choose 1 or 2. Try again.")

    if not record_result(matches, selected_match[0], goals_1, goals_2,
                         penalty_winner):
        print("Error: Result could not be saved. No result changed.")
        return

    print(
        "Result saved: " + selected_match[2] + " " + str(goals_1)
        + " - " + str(goals_2) + " " + selected_match[3]
    )
    if penalty_winner is not None:
        print("Penalty winner: " + penalty_winner)
    if selected_match[1] == "F":
        winner = get_match_winner(selected_match)
        if winner is not None:
            print("CHAMPION: " + winner)


def handle_display_standings(groups, matches):
    """Show both group tables. Modifies: nothing."""
    if not groups:
        print("Error: Create groups and matches first.")
        return

    for group_index, group in enumerate(groups):
        print("\nGROUP " + chr(ord("A") + group_index) + " STANDINGS")
        display_standings(get_group_standings(group, matches))


def handle_simulate_result(groups, matches):
    """Show a What-If table without saving anything."""
    group_matches = get_group_matches(matches)
    if not group_matches:
        print("Error: Create groups and matches first.")
        return
    if any(match[1] in ("SF", "F") for match in matches):
        print("Error: Simulation is unavailable after the semi-finals are created.")
        return

    display_matches(group_matches)
    print("Enter M to return to the main menu.")
    selected_match = read_match(group_matches, [])
    if selected_match is None:
        return
    score = read_score(selected_match)
    if score is None:
        return

    group_index = 0 if selected_match[1] == "A" else 1
    original = get_group_standings(groups[group_index], group_matches)
    hypothetical = simulate_result(group_matches, groups, selected_match[0],
                                   score[0], score[1])
    if hypothetical is None:
        print("Error: Could not simulate this result.")
        return

    print("\nORIGINAL STANDINGS - Group " + selected_match[1])
    display_standings(original)
    print("\nHYPOTHETICAL STANDINGS - Group " + selected_match[1])
    display_standings(hypothetical[group_index])
    print("Original tournament unchanged.")


def handle_create_semifinals(groups, matches):
    """Create the semi-finals. Modifies: matches."""
    if not groups:
        print("Error: Create groups and matches first.")
        return
    if any(match[1] in ("SF", "F") for match in matches):
        print("Error: Semi-finals have already been created.")
        return

    semifinals = create_semifinals(matches, groups)
    if not semifinals:
        print("Error: Finish all group matches before creating semi-finals.")
        return

    matches.extend(semifinals)
    print("Semi-finals created.")
    display_matches(semifinals)


def handle_create_final(matches):
    """Create the final. Modifies: matches."""
    semifinals = [match for match in matches if match[1] == "SF"]
    if not semifinals:
        print("Error: Create semi-finals first.")
        return
    if any(match[1] == "F" for match in matches):
        print("Error: The final has already been created.")
        return

    final = create_final(semifinals)
    if not final:
        print("Error: Finish both semi-finals before creating the final.")
        return

    matches.extend(final)
    print("Final created.")
    display_matches(final)


def handle_display_knockout(matches):
    """Show knockout matches and the champion. Modifies: nothing."""
    knockout = [match for match in matches if match[1] in ("SF", "F")]
    if not knockout:
        print("Error: No knockout matches have been created.")
        return

    display_matches(knockout)
    finals = [match for match in knockout if match[1] == "F"]
    if finals:
        winner = get_match_winner(finals[0])
        if winner is not None:
            print("CHAMPION: " + winner)


def handle_exit():
    """Print the closing message."""
    print("Tournament Manager closed.")


def handle_choice(choice, teams, groups, matches):
    """Run one menu option. Returns: False to exit, otherwise True.
    Modifies: teams, groups or matches, depending on the option.
    """
    if choice == "0":
        handle_exit()
        return False
    elif choice == "1":
        handle_add_team(teams)
    elif choice == "2":
        handle_create_groups(teams, groups, matches)
    elif choice == "3":
        handle_display_group_matches(matches)
    elif choice == "4":
        handle_record_result(matches)
    elif choice == "5":
        handle_display_standings(groups, matches)
    elif choice == "6":
        handle_simulate_result(groups, matches)
    elif choice == "7":
        handle_create_semifinals(groups, matches)
    elif choice == "8":
        handle_create_final(matches)
    elif choice == "9":
        handle_display_knockout(matches)
    else:
        print("Error: Choose a listed option.")
    return True


def main():
    """Run the tests, then the menu loop."""
    tests_run()
    print("All tests passed.")
    teams = []
    groups = []
    matches = []
    while True:
        display_menu(teams)
        choice = input("Choose an option: ").strip()
        if not handle_choice(choice, teams, groups, matches):
            break


if __name__ == "__main__":
    main()