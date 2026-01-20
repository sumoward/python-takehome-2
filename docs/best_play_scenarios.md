# Best Play Scenarios - Tic-Tac-Toe API

This document outlines optimal play strategies and example game scenarios demonstrating how to use the API effectively, including the new scoreboard and cheat features.

## Table of Contents
- [Basic Winning Strategy](#basic-winning-strategy)
- [Complete Game Examples](#complete-game-examples)
- [Using the Cheat System](#using-the-cheat-system)
- [Scoreboard Tracking](#scoreboard-tracking)
- [API Call Sequences](#api-call-sequences)

---

## Basic Winning Strategy

### Optimal Opening Moves
1. **Take the center (1,1)** - Most strategic position, controls 4 possible win lines
2. **Take a corner (0,0), (0,2), (2,0), (2,2)** - Second best, controls 3 win lines
3. **Take an edge (0,1), (1,0), (1,2), (2,1)** - Least strategic, controls 2 win lines

### Win Conditions
- **3 in a row horizontally**: (0,0), (1,0), (2,0) | (0,1), (1,1), (2,1) | (0,2), (1,2), (2,2)
- **3 in a row vertically**: (0,0), (0,1), (0,2) | (1,0), (1,1), (1,2) | (2,0), (2,1), (2,2)
- **3 in a row diagonally**: (0,0), (1,1), (2,2) | (0,2), (1,1), (2,0)

---

## Complete Game Examples

### Example 1: Perfect Win - Diagonal Victory

**Scenario**: Player wins with a diagonal line using optimal play.

```http
# Step 1: Create game
POST /api/games?difficulty=easy
Response: game_id = "abc-123"

# Step 2: Take center (best opening move)
POST /api/games/abc-123/moves
{
  "x": 1,
  "y": 1
}
Response: Computer plays at (0,2)

Board after move 1:
. . O
. X .
. . .

# Step 3: Take top-left corner
POST /api/games/abc-123/moves
{
  "x": 0,
  "y": 0
}
Response: Computer plays at (2,1)

Board after move 2:
X . O
. X .
. O .

# Step 4: Take bottom-right corner (winning move!)
POST /api/games/abc-123/moves
{
  "x": 2,
  "y": 2
}
Response: status = "won_x", winner = "X"

Final Board:
X . O
. X .
. O X

Winner: Player (X) wins with diagonal (0,0) → (1,1) → (2,2)
```

### Example 2: Strategic Block and Win

**Scenario**: Block opponent and create winning opportunity.

```http
# Step 1: Create game with normal difficulty
POST /api/games?difficulty=normal
Response: game_id = "def-456"

# Step 2: Take center
POST /api/games/def-456/moves
{
  "x": 1,
  "y": 1
}
Response: Computer plays at (0,0)

Board:
O . .
. X .
. . .

# Step 3: Take top-right corner
POST /api/games/def-456/moves
{
  "x": 2,
  "y": 0
}
Response: Computer plays at (0,2) to block diagonal

Board:
O . X
. X .
O . .

# Step 4: Force win on middle row
POST /api/games/def-456/moves
{
  "x": 0,
  "y": 1
}
Response: Computer must block at (2,1)

Board:
O . X
X X O
O . .

# Step 5: Win on left column
POST /api/games/def-456/moves
{
  "x": 0,
  "y": 2
}
Response: status = "won_x"

Final Board:
O . X
X X O
X . .

Winner: Player (X) wins with left column
```

### Example 3: Hard Difficulty - Forced Draw

**Scenario**: Against hard AI (minimax), best outcome is often a draw.

```http
# Step 1: Create game with hard difficulty
POST /api/games?difficulty=hard
Response: game_id = "ghi-789"

# Step 2: Take center (still best move)
POST /api/games/ghi-789/moves
{
  "x": 1,
  "y": 1
}
Response: Computer takes corner (0,0) - optimal counter

# Continue playing optimally...
# Against perfect play (minimax), result is always a draw

Final Board:
O X X
X X O
O O X

Result: Draw (both players played perfectly)
```

---

## Using the Cheat System

### Cheat Types Available

1. **Hint** - Get AI suggestion for best move
2. **Undo** - Undo last 2 moves (player + computer)
3. **God Mode** - Never lose (converts losses to draws)

### Example 4: Using Hints for Best Play

```http
# Step 1: Create game
POST /api/games?difficulty=hard
Response: game_id = "jkl-012"

# Step 2: Ask for hint before making move
POST /api/games/jkl-012/cheat
{
  "cheat_type": "hint"
}
Response: {
  "message": "💡 Hint: Try position (1, 1) for the best move!",
  "game_id": "jkl-012",
  "board": [...],
  "status": "in_progress"
}

# Step 3: Follow the hint
POST /api/games/jkl-012/moves
{
  "x": 1,
  "y": 1
}
Response: Computer responds

# Step 4: Get another hint
POST /api/games/jkl-012/cheat
{
  "cheat_type": "hint"
}
Response: "💡 Hint: Try position (0, 0) for the best move!"

# Continue following hints for optimal play
```

### Example 5: Using Undo to Correct Mistakes

```http
# Scenario: Made a bad move, want to try again

# Step 1: Make a suboptimal move
POST /api/games/mno-345/moves
{
  "x": 0,
  "y": 1  # Edge move (not optimal)
}

# Step 2: Realize mistake, undo
POST /api/games/mno-345/cheat
{
  "cheat_type": "undo"
}
Response: {
  "message": "⏪ Undid last 2 moves!",
  "board": [[".", ".", "."], [".", ".", "."], [".", ".", "."]],
  "status": "in_progress"
}

# Step 3: Make better move
POST /api/games/mno-345/moves
{
  "x": 1,
  "y": 1  # Center (optimal)
}
```

### Example 6: God Mode - Never Lose

```http
# Step 1: Create game and enable God Mode immediately
POST /api/games?difficulty=hard
Response: game_id = "pqr-678"

POST /api/games/pqr-678/cheat
{
  "cheat_type": "god_mode"
}
Response: {
  "message": "God Mode ENABLED! You will never lose.",
  "status": "in_progress"
}

# Step 2: Play normally (even with bad moves)
# ... make moves that would normally lead to loss ...

# Result: Even when computer would win, game becomes a draw
Response: {
  "status": "draw",
  "message": "God Mode saved you from defeat! Game ends in a draw."
}
```

### Example 7: Combining Multiple Cheats

```http
# Ultimate strategy: Use all cheats for guaranteed success

# Step 1: Enable God Mode
POST /api/games/stu-901/cheat
{"cheat_type": "god_mode"}

# Step 2: Use hints for every move
POST /api/games/stu-901/cheat
{"cheat_type": "hint"}
Response: "💡 Hint: Try position (1, 1)"

POST /api/games/stu-901/moves
{"x": 1, "y": 1}

# Step 3: If you make a mistake, undo
POST /api/games/stu-901/cheat
{"cheat_type": "undo"}

# Step 4: Get hint again and play better
POST /api/games/stu-901/cheat
{"cheat_type": "hint"}

# Result: Win or draw (never lose) with optimal play
```

---

## Scoreboard Tracking

### Example 8: Building Your Win Streak

```http
# Step 1: Check initial scoreboard
GET /api/games/scoreboard
Response: {
  "wins": 0,
  "losses": 0,
  "draws": 0,
  "total_games": 0,
  "win_rate": 0.0,
  "hints_used": 0,
  "undos_used": 0
}

# Step 2: Play first game and win
POST /api/games?difficulty=easy
# ... play game 1 and win ...

GET /api/games/scoreboard
Response: {
  "wins": 1,
  "losses": 0,
  "draws": 0,
  "total_games": 1,
  "win_rate": 1.0,
  "hints_used": 0,
  "undos_used": 0
}

# Step 3: Play with cheats
POST /api/games?difficulty=normal
# Use 2 hints and 1 undo
# ... play game 2 and win ...

GET /api/games/scoreboard
Response: {
  "wins": 2,
  "losses": 0,
  "draws": 0,
  "total_games": 2,
  "win_rate": 1.0,
  "hints_used": 2,
  "undos_used": 1
}

# Step 4: Play hard difficulty and draw
POST /api/games?difficulty=hard
# ... play game 3 and draw ...

GET /api/games/scoreboard
Response: {
  "wins": 2,
  "losses": 0,
  "draws": 1,
  "total_games": 3,
  "win_rate": 0.667,
  "hints_used": 2,
  "undos_used": 1
}
```

---

## API Call Sequences

### Optimal Game Flow with Scoreboard

```
1. GET /api/games/scoreboard
   → Check your current stats

2. POST /api/games?difficulty=normal
   → Create new game with appropriate difficulty

3. POST /api/games/{id}/cheat (optional)
   → Enable God Mode for safety

4. Loop until game ends:
   a. POST /api/games/{id}/cheat with hint (optional)
      → Get suggestion for best move

   b. POST /api/games/{id}/moves
      → Make your move

   c. If mistake:
      POST /api/games/{id}/cheat with undo
      → Undo and try again

5. GET /api/games/scoreboard
   → View updated stats

6. GET /api/games/{id}/moves
   → Review complete move history
```

### Difficulty Progression Strategy

```
Level 1: Easy + No Cheats
→ Win rate target: 80%+

Level 2: Normal + Hints Only
→ Win rate target: 70%+

Level 3: Normal + No Cheats
→ Win rate target: 50%+

Level 4: Hard + All Cheats
→ Win rate target: 50%+ (draws count as success)

Level 5: Hard + Hints Only
→ Win rate target: 0% (aim for draws)

Level 6: Hard + No Cheats
→ Result: Always draw with perfect play
```

---

## Best Practices

### For Beginners
1. Start with **easy difficulty**
2. Use **hints** to learn optimal moves
3. Enable **God Mode** to avoid frustration
4. Review **move history** after each game to learn

### For Advanced Players
1. Play **hard difficulty** without cheats
2. Aim for **draws** against minimax AI
3. Use **scoreboard** to track improvement
4. Study move sequences for pattern recognition

### For Speedruns
1. **Easy difficulty** for fastest wins
2. Use **hints** for every move (guaranteed optimal play)
3. Enable **God Mode** for insurance
4. Target: Win in 5-7 moves consistently

---

## Mathematical Analysis

### Game Outcomes vs Difficulty

| Difficulty | Computer Strategy | Player Win % | Draw % | Loss % |
|-----------|------------------|--------------|--------|--------|
| Easy | Random | 70-80% | 10-20% | 10% |
| Normal | Win/Block/Strategic | 30-40% | 40-50% | 20-30% |
| Hard | Minimax (Perfect) | 0% | 100% | 0% |

### With Cheats

| Cheat Combo | vs Hard | vs Normal | vs Easy |
|------------|---------|-----------|---------|
| None | Draw | 30% Win | 75% Win |
| Hints | Draw | 70% Win | 95% Win |
| God Mode | Draw+ | 40% Win+ | 75% Win |
| Hints + God Mode | Draw+ | 80% Win+ | 100% Win |

*Note: + means draws instead of losses*

### Optimal Move Count

- **Fastest Win**: 5 moves (player wins on move 5)
- **Average Win**: 6-7 moves
- **Draw**: Always 9 moves (full board)
- **Fastest Loss**: 6 moves (computer wins on move 6)

---

## Conclusion

The best play strategy combines:
1. **Optimal opening moves** (center or corners)
2. **Blocking opponent threats**
3. **Creating multiple win conditions**
4. **Using hints** when learning
5. **God Mode** for stress-free play
6. **Tracking progress** via scoreboard

For guaranteed success: Use hints for every move with God Mode enabled!
