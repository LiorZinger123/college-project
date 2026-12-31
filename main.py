# Project: Tournament Manager
# Students: אורי נגאוקר, ליאור זינגר
# Run: open in Google Colab and run the code cell
# Environment: <Colab / VS Code>, standard Python only

# ================= Tournament logic =================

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

from test import run_tests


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
                # int() may reject an extremely long number.
                pass
        print("Error: Enter a non-negative integer. Try again.")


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


def display_standings(standings):
    """Receives a ranked standings table. Prints it and returns None.
    Does not modify the standings or their order.
    """
    team_width = len("Team")
    for row in standings:
        if len(row[0]) > team_width:
            team_width = len(row[0])

    # Standings row: [team, P, W, D, L, GF, GA, GD, Pts]
    header = "Pos".rjust(3) + "  " + "Team".ljust(team_width)
    for column in ["P", "W", "D", "L", "GF", "GA", "GD", "Pts"]:
        header += " " + column.rjust(4)
    print(header)
    print("-" * len(header))

    for index in range(len(standings)):
        row = standings[index]
        line = str(index + 1).rjust(3) + "  " + row[0].ljust(team_width)
        for value in row[1:]:
            line += " " + str(value).rjust(4)
        print(line)


def main():
    """
    Receives no arguments. Runs the tests and tournament menu until Exit.
    Returns None. Maintains the local teams, groups and matches lists.
    """
    run_tests()
    print("All tests passed.")
    teams = []
    groups = []
    matches = []

    while True:
        print("\n============================================")
        print("         TOURNAMENT MANAGER")
        print("============================================")
        print("Teams registered: " + str(len(teams)) + "/8")
        print("--------------------------------------------")
        print("MAIN MENU")
        print("--------------------------------------------")
        print("1. Add team")
        print("2. Create groups and matches")
        print("3. Display group matches")
        print("4. Record / edit result")
        print("5. Display group standings")
        print("6. Create semi-finals")
        print("7. Create final")
        print("8. Display knockout stage / champion")
        print("0. Exit")
        print("--------------------------------------------")

        choice = input("Choose an option: ").strip()
        group_matches = []
        semifinals = []
        finals = []
        for match in matches:
            if match[1] in ["A", "B"]:
                group_matches.append(match)
            elif match[1] == "SF":
                semifinals.append(match)
            elif match[1] == "F":
                finals.append(match)

        # 1. Register teams.
        if choice == "1":
            if len(teams) == 8:
                print("Registration closed: 8 teams already registered.")
                continue
            print("Enter M to return to the main menu.")
            while True:
                team_name = input("Enter team name: ").strip()
                if team_name.upper() == "M":
                    print("Operation cancelled.")
                    break
                if add_team(teams, team_name):
                    print("Team added: " + team_name)
                    print("Registered: " + str(len(teams)) + "/8")
                    break
                elif team_name == "":
                    print("Error: Team name cannot be empty. Try again.")
                else:
                    print("Error: Team already exists. Try another name.")

        # 2. Create groups and their matches.
        elif choice == "2":
            if groups or matches:
                print("Error: Groups and matches have already been created.")
            elif len(teams) != 8:
                print("Error: Exactly 8 teams must be registered first.")
            else:
                new_groups = create_groups(teams)
                new_matches = generate_group_matches(new_groups)
                if not new_groups or len(new_matches) != 12:
                    print("Error: Could not create groups and all 12 group matches.")
                else:
                    groups = new_groups
                    matches = new_matches
                    print("Groups and matches created successfully.")
                    print("Group A: " + ", ".join(groups[0]))
                    print("Group B: " + ", ".join(groups[1]))
                    print("Group matches created: " + str(len(matches)))

        # 3. Show the group fixtures and scores.
        elif choice == "3":
            if not group_matches:
                print("Error: Create groups and matches first.")
            else:
                display_matches(group_matches)

        # 4. Enter or edit a match result.
        elif choice == "4":
            if not matches:
                print("Error: Create groups and matches first.")
                continue
            display_matches(matches)
            print("Enter M to return to the main menu.")
            match = read_match(matches, get_locked_stages(matches))
            if match is None:
                continue
            goals_1 = read_int("Enter goals for " + match[2] + ": ")
            if goals_1 is None:
                continue
            goals_2 = read_int("Enter goals for " + match[3] + ": ")
            if goals_2 is None:
                continue

            penalty_winner = None
            if match[1] in ["SF", "F"] and goals_1 == goals_2:
                print("Knockout draw: Select the penalty winner.")
                print("1. " + match[2])
                print("2. " + match[3])
                while True:
                    penalty_choice = read_int("Penalty winner (1 or 2): ")
                    if penalty_choice is None:
                        break
                    if penalty_choice == 1 or penalty_choice == 2:
                        penalty_winner = match[penalty_choice + 1]
                        break
                    print("Error: Choose 1 or 2. Try again.")
                if penalty_winner is None:
                    continue

            if record_result(matches, match[0], goals_1, goals_2, penalty_winner):
                print("Result saved: " + match[2] + " " + str(goals_1)
                      + " - " + str(goals_2) + " " + match[3])
                if penalty_winner is not None:
                    print("Penalty winner: " + penalty_winner)
                if match[1] == "F":
                    winner = get_match_winner(match)
                    if winner is not None:
                        print("CHAMPION: " + winner)
            else:
                print("Error: Result could not be saved. No result changed.")

        # 5. Display the official standings.
        elif choice == "5":
            if not groups:
                print("Error: Create groups and matches first.")
            else:
                stages = ["A", "B"]
                for index in range(2):
                    print("\nGROUP " + stages[index] + " STANDINGS")
                    standings = calculate_standings(groups[index], group_matches)
                    display_standings(rank_standings(standings))

        # 6. Create the two semi-finals from the ranked groups.
        elif choice == "6":
            if not groups:
                print("Error: Create groups and matches first.")
            elif semifinals or finals:
                print("Error: Semi-finals have already been created.")
            else:
                ranked_a = rank_standings(calculate_standings(groups[0], group_matches))
                ranked_b = rank_standings(calculate_standings(groups[1], group_matches))
                new_semifinals = create_semifinals(group_matches, ranked_a, ranked_b)
                if not new_semifinals:
                    print("Error: Finish all group matches before creating semi-finals.")
                else:
                    matches.extend(new_semifinals)
                    print("Semi-finals created.")
                    display_matches(new_semifinals)

        # 7. Create the final from the semi-final winners.
        elif choice == "7":
            if not semifinals:
                print("Error: Create semi-finals first.")
            elif finals:
                print("Error: The final has already been created.")
            else:
                new_final = create_final(semifinals)
                if not new_final:
                    print("Error: Finish both semi-finals before creating the final.")
                else:
                    matches.extend(new_final)
                    print("Final created.")
                    display_matches(new_final)

        # 8. Show knockout results and champion.
        elif choice == "8":
            if not semifinals and not finals:
                print("Error: No knockout matches have been created.")
            else:
                display_matches(semifinals + finals)
                if finals:
                    winner = get_match_winner(finals[0])
                    if winner is not None:
                        print("CHAMPION: " + winner)

        elif choice == "0":
            print("Tournament Manager closed.")
            break
        else:
            print("Error: Choose a listed option.")

if __name__ == "__main__":
    main()