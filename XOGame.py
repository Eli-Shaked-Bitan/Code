import random
import time
import csv
import os
from datetime import datetime


class XOGame:
    def __init__(self, starting_player='X'):
        self.starting_player = starting_player.upper() if starting_player.upper() in ('X', 'O') else 'X'
        self.reset_board()

    def reset_board(self):
        self.board = [[" " for _ in range(3)] for _ in range(3)]
        self.available_positions = [(r, c) for r in range(3) for c in range(3)]
        self.current_player = self.starting_player

    def print_board(self):
        for r in range(3):
            print(" | ".join(self.board[r]))
            if r < 2:
                print("--+---+--")

    def get_available_positions(self):
        return list(self.available_positions)

    def is_valid_move(self, row, col):
        if not (0 <= row <= 2 and 0 <= col <= 2):
            return False
        if self.board[row][col] != " ":
            return False
        if self.is_game_over():
            return False
        return True

    def make_move(self, row, col):
        if not self.is_valid_move(row, col):
            return False
        self.board[row][col] = self.current_player
        if (row, col) in self.available_positions:
            self.available_positions.remove((row, col))
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        return True

    def make_random_move(self):
        if not self.available_positions or self.is_game_over():
            return None
        pos = random.choice(self.available_positions)
        self.make_move(pos[0], pos[1])
        return pos

    def check_winner(self):
        b = self.board
        # Check rows
        for r in range(3):
            if b[r][0] != " " and b[r][0] == b[r][1] == b[r][2]:
                return b[r][0]
        # Check columns
        for c in range(3):
            if b[0][c] != " " and b[0][c] == b[1][c] == b[2][c]:
                return b[0][c]
        # Check diagonals
        if b[0][0] != " " and b[0][0] == b[1][1] == b[2][2]:
            return b[0][0]
        if b[0][2] != " " and b[0][2] == b[1][1] == b[2][0]:
            return b[0][2]
        return None

    def is_board_full(self):
        return len(self.available_positions) == 0

    def is_game_over(self):
        return self.check_winner() is not None or self.is_board_full()

    def play_game(self, interactive=True, show_moves=True):
        while not self.is_game_over():
            if interactive:
                moved = False
                while not moved:
                    try:
                        entry = input(f"Player {self.current_player} enter row,col (0-2): ")
                        r_str, c_str = entry.split(',')
                        r, c = int(r_str.strip()), int(c_str.strip())
                    except Exception:
                        print("Invalid input. Try again.")
                        continue
                    if not self.is_valid_move(r, c):
                        print("Invalid move. Try again.")
                        continue
                    self.make_move(r, c)
                    moved = True
            else:
                pos = self.make_random_move()
                if pos is None:
                    break
                if show_moves:
                    print(f"Player { 'O' if self.current_player=='X' else 'X' } moved to {pos}")

            if show_moves:
                self.print_board()

            winner = self.check_winner()
            if winner:
                if show_moves:
                    print(f"Player {winner} won!")
                return winner, self.board

        if show_moves:
            print("It's a tie!")
        return None, self.board

# XOTournament Class

class XOTournament:
    def __init__(self, num_games=100, csv_filename="tournament_results.csv"):
        self.num_games = num_games
        self.csv_filename = csv_filename
        self.reset_tournament()

    def reset_tournament(self):
        self.results = []
        self.x_wins = 0
        self.o_wins = 0
        self.ties = 0

    def run_single_game(self, game_number):
        start_time = time.time()
        game = XOGame(starting_player='X')
        moves_count = 0

        while not game.is_game_over():
            game.make_random_move()
            moves_count += 1

        duration = (time.time() - start_time) * 1000  
        winner = game.check_winner()
        final_board_str = ";".join(["".join(row) for row in game.board])
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if winner == 'X':
            self.x_wins += 1
        elif winner == 'O':
            self.o_wins += 1
        else:
            self.ties += 1
            winner = "Tie"

        game_data = {
            'game_number': game_number,
            'winner': winner,
            'moves_count': moves_count,
            'duration': round(duration, 2),
            'final_board': final_board_str,
            'timestamp': timestamp
        }
        self.record_game_result(game_data)

    def run_tournament(self):
        print(f"Starting tournament of {self.num_games} games...")
        self.reset_tournament()
        self.backup_existing_file()

        for i in range(1, self.num_games + 1):
            self.run_single_game(i)

            
            if i % 50 == 0 or i == self.num_games:
                self.save_results_to_csv()

        print("Tournament finished!")
        self.print_detailed_stats()

    def record_game_result(self, game_data):
        self.results.append(game_data)

    def backup_existing_file(self):
        if os.path.exists(self.csv_filename):
            backup_name = self.csv_filename.replace(".csv",
                                f"_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
            try:
                os.rename(self.csv_filename, backup_name)
                print(f"Backup created: {backup_name}")
            except Exception as e:
                print(f" Warning: Could not create backup ({e})")

    def save_results_to_csv(self):
        try:
            with open(self.csv_filename, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=[
                    "Game_Number", "Winner", "Moves_Count", "Duration_MS", "Final_Board", "Timestamp"
                ])
                writer.writeheader()
                for r in self.results:
                    writer.writerow({
                        "Game_Number": r['game_number'],
                        "Winner": r['winner'],
                        "Moves_Count": r['moves_count'],
                        "Duration_MS": r['duration'],
                        "Final_Board": r['final_board'],
                        "Timestamp": r['timestamp']
                    })
            print(f"Results saved to {self.csv_filename}")
        except Exception as e:
            print(f" Error saving results: {e}")

    def print_basic_stats(self):
        total = len(self.results)
        print(f"\nTotal games: {total}")
        print(f"X wins: {self.x_wins}")
        print(f"O wins: {self.o_wins}")
        print(f"Ties: {self.ties}")

    def print_detailed_stats(self):
        self.print_basic_stats()
        print(f"X win %: {self.get_win_percentage('X'):.2f}%")
        print(f"O win %: {self.get_win_percentage('O'):.2f}%")
        print(f"Average moves: {self.get_average_game_length():.2f}")
        print(f"Average duration (ms): {self.get_average_duration():.2f}")

    def get_win_percentage(self, player):
        total = len(self.results)
        if total == 0:
            return 0
        wins = sum(1 for r in self.results if r['winner'] == player)
        return (wins / total) * 100

    def get_average_game_length(self):
        if not self.results:
            return 0
        return sum(int(r['moves_count']) for r in self.results) / len(self.results)

    def get_average_duration(self):
        if not self.results:
            return 0
        return sum(float(r['duration']) for r in self.results) / len(self.results)

# Main
if __name__ == "__main__":
    print("Choose mode:\n1) Play interactive game\n2) Run tournament")
    mode = input("Enter 1 or 2: ").strip()
    if mode == '1':
        game = XOGame(starting_player='X')
        game.play_game(interactive=True, show_moves=True)
    elif mode == '2':
        tournament = XOTournament(num_games=120)
        tournament.run_tournament()
    else:
        print("Invalid option. Exiting.")
