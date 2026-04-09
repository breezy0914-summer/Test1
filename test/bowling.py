#!/usr/bin/env python3
"""Terminal Bowling Game - simple input version"""

import random
import os
import time


class BowlingGame:
    def __init__(self):
        self.reset()

    def reset(self):
        self.frames = [[] for _ in range(10)]
        self.current_frame = 0
        self.game_over = False
        self.scores = [0] * 10

    def throw(self, pins_knocked):
        if self.game_over:
            return False, False, False

        frame = self.frames[self.current_frame]
        frame.append(pins_knocked)

        is_strike = False
        is_spare = False
        frame_complete = False

        if self.current_frame < 9:
            if pins_knocked == 10 and len(frame) == 1:
                is_strike = True
                frame_complete = True
            elif len(frame) == 2:
                if sum(frame) == 10:
                    is_spare = True
                frame_complete = True
        else:
            if len(frame) == 1:
                if pins_knocked == 10:
                    is_strike = True
            elif len(frame) == 2:
                if sum(frame[:2]) == 10 and frame[0] != 10:
                    is_spare = True
                if sum(frame) < 10:
                    frame_complete = True
                    self.game_over = True
            elif len(frame) == 3:
                frame_complete = True
                self.game_over = True

        if frame_complete and self.current_frame < 9:
            self.current_frame += 1

        self._calculate_scores()
        return frame_complete, is_strike, is_spare

    def _calculate_scores(self):
        all_throws = []
        for frame in self.frames:
            all_throws.extend(frame)

        score = 0
        throw_idx = 0

        for frame_num in range(10):
            frame = self.frames[frame_num]
            if not frame:
                break

            if frame_num < 9:
                if len(frame) == 1 and frame[0] == 10:
                    if throw_idx + 2 < len(all_throws):
                        score += 10 + all_throws[throw_idx + 1] + all_throws[throw_idx + 2]
                        self.scores[frame_num] = score
                    throw_idx += 1
                elif len(frame) == 2:
                    if sum(frame) == 10:
                        if throw_idx + 2 < len(all_throws):
                            score += 10 + all_throws[throw_idx + 2]
                            self.scores[frame_num] = score
                    else:
                        score += sum(frame)
                        self.scores[frame_num] = score
                    throw_idx += 2
            else:
                score += sum(frame)
                self.scores[frame_num] = score

    def pins_remaining(self):
        frame = self.frames[self.current_frame]

        if self.current_frame < 9:
            if not frame:
                return 10
            return 10 - frame[0]
        else:
            if not frame:
                return 10
            if len(frame) == 1:
                return 10 if frame[0] == 10 else 10 - frame[0]
            if len(frame) == 2:
                if frame[0] == 10 and frame[1] == 10:
                    return 10
                if frame[0] == 10:
                    return 10 - frame[1]
                if sum(frame[:2]) == 10:
                    return 10
                return 0
        return 10

    def total_score(self):
        for i in range(9, -1, -1):
            if self.scores[i] > 0:
                return self.scores[i]
        return 0


def clear_screen():
    os.system('clear')


def draw_pins(standing_pins):
    pin_layout = [
        [7, 8, 9, 10],
        [4, 5, 6],
        [2, 3],
        [1],
    ]

    print("  Pins:")
    for row in pin_layout:
        indent = " " * (4 - len(row))
        line = indent
        for pin in row:
            if pin in standing_pins:
                line += "[O] "
            else:
                line += " .  "
        print(f"    {line}")
    print()


def draw_scoreboard(game):
    print("  " + "-" * 56)
    header = "  |"
    for i in range(10):
        header += f" {i+1:^4} |"
    print(header)
    print("  " + "-" * 56)

    throws_row = "  |"
    for i in range(10):
        frame = game.frames[i]
        if not frame:
            cell = "    "
        elif i < 9:
            if len(frame) == 1 and frame[0] == 10:
                cell = " X  "
            elif len(frame) == 2:
                if sum(frame) == 10:
                    cell = f"{frame[0]}/  "
                else:
                    cell = f"{frame[0]}-{frame[1]} "
            else:
                cell = f"{frame[0]}   "
        else:
            cell = ""
            for j, throw in enumerate(frame):
                if throw == 10:
                    cell += "X"
                elif j > 0 and frame[j-1] != 10 and frame[j-1] + throw == 10:
                    cell += "/"
                else:
                    cell += str(throw)
            cell = cell.ljust(4)
        throws_row += f" {cell} |"
    print(throws_row)
    print("  " + "-" * 56)

    scores_row = "  |"
    for i in range(10):
        score = str(game.scores[i]) if game.scores[i] > 0 else ""
        scores_row += f" {score:^4} |"
    print(scores_row)
    print("  " + "-" * 56)


def get_standing_pins(game):
    frame = game.frames[game.current_frame]

    if not frame:
        return list(range(1, 11))

    if game.current_frame < 9:
        knocked = frame[0]
        return list(range(knocked + 1, 11))
    else:
        if len(frame) == 1:
            return list(range(1, 11)) if frame[0] == 10 else list(range(frame[0] + 1, 11))
        elif len(frame) == 2:
            if frame[0] == 10 and frame[1] == 10:
                return list(range(1, 11))
            if frame[0] == 10:
                return list(range(frame[1] + 1, 11))
            if sum(frame[:2]) == 10:
                return list(range(1, 11))
            return list(range(sum(frame) + 1, 11))

    return list(range(1, 11))


def do_throw(game, power, aim):
    pins_remaining = game.pins_remaining()

    power_factor = power / 10
    accuracy = 1 - abs(aim - 5) / 4
    luck = random.uniform(0.75, 1.0)

    knockdown = int(pins_remaining * power_factor * accuracy * luck)
    knockdown = min(knockdown, pins_remaining)

    if knockdown == 0 and power_factor > 0.3:
        knockdown = 1

    if power_factor > 0.9 and accuracy > 0.9:
        knockdown = pins_remaining

    frame_complete, is_strike, is_spare = game.throw(knockdown)

    clear_screen()
    print("=" * 60)
    draw_scoreboard(game)
    print()
    draw_pins(get_standing_pins(game))
    print()

    if is_strike:
        print("  *** STRIKE! ***".center(60))
    elif is_spare:
        print("  *** SPARE! ***".center(60))
    elif knockdown == 0:
        print("  GUTTER BALL!".center(60))
    else:
        print(f"  Knocked down {knockdown} pins!".center(60))
    print()

    if not game.game_over:
        input("  Press Enter for next throw...")


def ai_throw():
    power = random.randint(6, 10)
    aim = random.randint(3, 7)
    return power, aim


def play():
    game = BowlingGame()
    player_turn = True

    while not game.game_over:
        clear_screen()
        print("=" * 60)
        print("  BOWLING GAME".center(60))
        print("=" * 60)
        print()

        draw_scoreboard(game)
        print()

        pins_remaining = game.pins_remaining()
        standing = get_standing_pins(game)
        draw_pins(standing)

        frame_num = game.current_frame + 1

        if frame_num > 2:
            player_turn = False

        if player_turn:
            print(f"  Frame: {frame_num}/10  |  Pins remaining: {pins_remaining}  [YOUR TURN]")
            print()

            print("  Set your throw:")
            print()

            while True:
                try:
                    power = int(input(f"  Power (1-10): "))
                    if 1 <= power <= 10:
                        break
                    print("  Enter a number between 1 and 10!")
                except ValueError:
                    print("  Please enter a number!")

            while True:
                try:
                    aim = int(input(f"  Aim (1=left, 5=center, 9=right): "))
                    if 1 <= aim <= 9:
                        break
                    print("  Enter a number between 1 and 9!")
                except ValueError:
                    print("  Please enter a number!")
        else:
            print(f"  Frame: {frame_num}/10  |  Pins remaining: {pins_remaining}  [AI TURN]")
            print()

            power, aim = ai_throw()
            print(f"  AI chose Power: {power}, Aim: {aim}")
            print()
            time.sleep(1)

        do_throw(game, power, aim)

    clear_screen()
    print("=" * 60)
    print("  GAME OVER!".center(60))
    print("=" * 60)
    print()
    draw_scoreboard(game)
    print()
    print(f"  Final Score: {game.total_score()}".center(60))
    print()
    print("=" * 60)

    while True:
        choice = input("\n  Play again? (y/n): ").strip().lower()
        if choice == 'y':
            play()
            break
        elif choice == 'n':
            print("  Thanks for playing!")
            break


if __name__ == "__main__":
    play()
