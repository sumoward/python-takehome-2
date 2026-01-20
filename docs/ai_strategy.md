# AI Strategy for Tic-Tac-Toe - Difficulty Levels

## Overview

This document describes three AI difficulty levels for our Tic-Tac-Toe game and the strategies to implement them.

## Difficulty Levels

### Easy (Current Implementation)
**Strategy:** Random move selection
**Skill Level:** Beginner
**Win Rate vs Random Player:** ~33% win, ~33% lose, ~33% draw

### Normal (Defensive Strategy)
**Strategy:** Block player wins, otherwise random
**Skill Level:** Intermediate
**Win Rate vs Random Player:** ~70% win or draw

### Hard (Perfect Strategy - Minimax)
**Strategy:** Minimax algorithm with optimal play
**Skill Level:** Unbeatable
**Win Rate vs Perfect Player:** ~90% draw, ~10% win (if player makes mistake)

---

## Strategy 1: Easy - Random Moves

### Description
Select a random empty position on the board. No strategic thinking involved.

### Algorithm
```python
def easy_ai(board: Board) -> Tuple[int, int]:
    """Random move selection."""
    empty_positions = get_empty_positions(board)
    return random.choice(empty_positions)
```

### Pros
- ✅ Very simple to implement
- ✅ Fast (O(1) time complexity)
- ✅ Unpredictable gameplay
- ✅ Good for beginners learning the game

### Cons
- ❌ Misses obvious wins
- ❌ Doesn't block opponent wins
- ❌ Easy to defeat

### Example
```
Board:
X | X | .
---------
. | O | .
---------
. | . | .

Easy AI might choose any empty position randomly:
(2,0), (0,1), (2,1), (0,2), (1,2), or (2,2)

Problem: Doesn't block X's win at (2,0)!
```

---

## Strategy 2: Normal - Defensive Play

### Description
Use simple heuristics to make smarter moves:
1. **Win if possible** - Take winning move if available
2. **Block opponent** - Block if opponent can win next turn
3. **Center preference** - Take center if available
4. **Corner preference** - Take corner over edge
5. **Random** - Otherwise pick randomly

### Algorithm
```python
def normal_ai(board: Board, player: Player) -> Tuple[int, int]:
    """Strategic move with win detection and blocking."""
    opponent = "X" if player == "O" else "O"

    # 1. Try to win
    winning_move = find_winning_move(board, player)
    if winning_move:
        return winning_move

    # 2. Block opponent's winning move
    blocking_move = find_winning_move(board, opponent)
    if blocking_move:
        return blocking_move

    # 3. Take center if available
    if board[1][1] == ".":
        return (1, 1)

    # 4. Take a corner
    corners = [(0, 0), (0, 2), (2, 0), (2, 2)]
    empty_corners = [c for c in corners if board[c[1]][c[0]] == "."]
    if empty_corners:
        return random.choice(empty_corners)

    # 5. Take any edge
    edges = [(1, 0), (0, 1), (2, 1), (1, 2)]
    empty_edges = [e for e in edges if board[e[1]][e[0]] == "."]
    if empty_edges:
        return random.choice(empty_edges)

    # 6. Fallback to random
    empty = get_empty_positions(board)
    return random.choice(empty)

def find_winning_move(board: Board, player: Player) -> Optional[Tuple[int, int]]:
    """Find a move that wins the game for the given player."""
    empty = get_empty_positions(board)

    for x, y in empty:
        # Try the move
        test_board = make_move(board, x, y, player)
        # Check if it wins
        if check_winner(test_board) == player:
            return (x, y)

    return None
```

### Complexity Analysis
- **Time:** O(9 × 8) = O(1) - Checks each empty position for win/block
- **Space:** O(1) - No significant extra memory

### Strategic Positions

**Priority Order:**
```
1. Center (highest value)
┌───┬───┬───┐
│ 3 │ 2 │ 3 │  Legend:
├───┼───┼───┤  1 = Center (4 win lines)
│ 2 │ 1 │ 2 │  2 = Edge (3 win lines)
├───┼───┼───┤  3 = Corner (3 win lines)
│ 3 │ 2 │ 3 │
└───┴───┴───┘
```

### Example
```
Board:
X | X | .
---------
. | O | .
---------
. | . | .

Normal AI analysis:
1. Check for win: None available
2. Check for block: X can win at (2,0) - BLOCK IT!

Result: O moves to (2,0)

X | X | O  ← Blocked!
---------
. | O | .
---------
. | . | .
```

### Pros
- ✅ Blocks obvious threats
- ✅ Takes winning opportunities
- ✅ Strategic center and corner control
- ✅ Still beatable (fun for players)
- ✅ Fast execution

### Cons
- ❌ Doesn't plan ahead multiple moves
- ❌ Doesn't create forks (multiple winning threats)
- ❌ Can be beaten by advanced tactics

---

## Strategy 3: Hard - Minimax Algorithm

### Description
Use the **Minimax algorithm** with **alpha-beta pruning** to play perfectly. This algorithm explores all possible game states and chooses the move that leads to the best outcome assuming both players play optimally.

### Game Theory Background

Tic-Tac-Toe is a **solved game**:
- With perfect play from both sides, the game always ends in a draw
- The first player (X) can force a draw
- The second player (O) can force a draw
- Neither player can force a win against perfect defense

### Minimax Concept

**Principle:**
- Maximize your minimum guaranteed score
- Assume opponent also plays optimally

**Scoring:**
- +10: AI wins
- -10: Player wins
- 0: Draw

**Process:**
1. Recursively simulate all possible moves
2. Evaluate terminal states (win/lose/draw)
3. Backtrack scores up the game tree
4. AI (maximizer) picks highest score
5. Player (minimizer) picks lowest score

### Algorithm

```python
def hard_ai(board: Board, player: Player, depth: int = 0) -> Tuple[int, int]:
    """Perfect play using Minimax algorithm."""
    opponent = "X" if player == "O" else "O"
    best_score = float('-inf')
    best_move = None

    for x, y in get_empty_positions(board):
        # Make move
        new_board = make_move(board, x, y, player)

        # Evaluate this move
        score = minimax(new_board, opponent, player, depth + 1, False)

        # Track best move
        if score > best_score:
            best_score = score
            best_move = (x, y)

    return best_move

def minimax(
    board: Board,
    current_player: Player,
    ai_player: Player,
    depth: int,
    is_maximizing: bool,
    alpha: float = float('-inf'),
    beta: float = float('inf')
) -> int:
    """
    Minimax algorithm with alpha-beta pruning.

    Args:
        board: Current board state
        current_player: Who's turn it is
        ai_player: The AI player (maximizer)
        depth: Current depth in tree
        is_maximizing: True if maximizing player's turn
        alpha: Best score for maximizer
        beta: Best score for minimizer

    Returns:
        Best score for this position
    """
    # Check terminal conditions
    winner = check_winner(board)

    if winner == ai_player:
        return 10 - depth  # Prefer faster wins
    elif winner is not None:
        return depth - 10  # Prefer slower losses
    elif is_draw(board):
        return 0

    opponent = "X" if current_player == "O" else "O"

    if is_maximizing:
        # AI's turn - maximize score
        max_score = float('-inf')

        for x, y in get_empty_positions(board):
            new_board = make_move(board, x, y, current_player)
            score = minimax(new_board, opponent, ai_player, depth + 1, False, alpha, beta)
            max_score = max(max_score, score)
            alpha = max(alpha, score)

            # Alpha-beta pruning
            if beta <= alpha:
                break

        return max_score
    else:
        # Opponent's turn - minimize score
        min_score = float('inf')

        for x, y in get_empty_positions(board):
            new_board = make_move(board, x, y, current_player)
            score = minimax(new_board, opponent, ai_player, depth + 1, True, alpha, beta)
            min_score = min(min_score, score)
            beta = min(beta, score)

            # Alpha-beta pruning
            if beta <= alpha:
                break

        return min_score
```

### Game Tree Example

```
Current Board (O to move):
X | . | .
---------
. | O | .
---------
. | . | X

Game Tree (simplified):
                   Current State
                   /      |      \
                  /       |       \
          O→(1,0)    O→(2,0)    O→(0,1) ...
             /          |           \
          X moves    X moves      X moves
         /  |  \     / | \       /  |  \
        ... ... ... ... ... ... ... ... ...
                      ↓
            Evaluate all leaf nodes
                      ↓
            Propagate scores up
                      ↓
         Choose move with best score
```

### Complexity Analysis

**Without Pruning:**
- **Time:** O(9!) ≈ 362,880 states worst case (first move)
- **Space:** O(9) depth of recursion

**With Alpha-Beta Pruning:**
- **Time:** O(√(9!)) ≈ ~600 states (reduced significantly)
- **Space:** O(9) depth of recursion

**In Practice:**
- First move (empty board): ~150,000-200,000 nodes
- Mid-game (5 moves made): ~1,000-5,000 nodes
- Late game (7 moves made): ~10-100 nodes

### Optimizations

#### 1. Alpha-Beta Pruning
Skips branches that cannot affect the final decision.

```
If maximizer found score α and minimizer found score β:
If β ≤ α, prune remaining branches (they won't be chosen)
```

#### 2. Move Ordering
Check best moves first to trigger more pruning:
- Center
- Corners
- Edges

#### 3. Depth Penalty
Prefer faster wins and slower losses:
- Win score: `10 - depth`
- Loss score: `depth - 10`

```
Example:
Win in 1 move: 10 - 1 = 9
Win in 3 moves: 10 - 3 = 7
Choose first option!
```

#### 4. Symmetry Detection (Advanced)
Tic-Tac-Toe has 8-way symmetry. Can reduce search space by ~8x.

### Perfect Opening Moves

If AI goes first (O):
```
Best opening: Center
. | . | .        . | . | .
---------        ---------
. | O | .   OR   O | . | .  (Corner)
---------        ---------
. | . | .        . | . | .
```

If player goes first and takes center (X):
```
Best response: Corner
. | . | .
---------
. | X | .
---------
O | . | .  ← Take any corner
```

If player goes first and takes corner (X):
```
Best response: Center
X | . | .
---------
. | O | .  ← Take center
---------
. | . | .
```

### Pros
- ✅ Unbeatable (perfect play)
- ✅ Demonstrates AI theory
- ✅ Educational value
- ✅ Alpha-beta pruning makes it fast

### Cons
- ❌ Complex to implement
- ❌ May frustrate players (too hard)
- ❌ Slower than heuristic strategies
- ❌ Always draws against good players

---

## Comparison Matrix

| Feature | Easy | Normal | Hard |
|---------|------|--------|------|
| **Implementation** | Trivial | Moderate | Complex |
| **Code Lines** | ~5 | ~30 | ~60 |
| **Time Complexity** | O(1) | O(1) | O(9!) with pruning |
| **Typical Response** | <1ms | <1ms | 1-50ms |
| **Win vs Random** | 33% | 70% | 95% |
| **Win vs Good** | 5% | 30% | 50% |
| **Win vs Perfect** | 0% | 0% | 0% (draw) |
| **Player Experience** | Easy, fun | Challenging | Frustrating |
| **Strategic Depth** | None | Basic | Perfect |

---

## Implementation Recommendation

### Phase 1: Add Difficulty Parameter
```python
class Game(BaseModel):
    # ... existing fields ...
    difficulty: Literal["easy", "normal", "hard"] = "easy"

class MoveRequest(BaseModel):
    x: int
    y: int
    # Difficulty is set at game creation, not per move
```

### Phase 2: AI Dispatcher
```python
def get_computer_move_by_difficulty(
    board: Board,
    player: Player,
    difficulty: str
) -> Tuple[int, int]:
    """Route to appropriate AI based on difficulty."""
    if difficulty == "easy":
        return easy_ai(board)
    elif difficulty == "normal":
        return normal_ai(board, player)
    elif difficulty == "hard":
        return hard_ai(board, player)
    else:
        raise ValueError(f"Unknown difficulty: {difficulty}")
```

### Phase 3: Update API
```python
@router.post("", response_model=GameResponse, status_code=201)
async def create_game(difficulty: str = "easy") -> GameResponse:
    """Create game with specified difficulty."""
    if difficulty not in ["easy", "normal", "hard"]:
        raise HTTPException(400, "Invalid difficulty")

    game = Game(difficulty=difficulty)
    storage.create_game(game)
    # ...
```

---

## Testing Strategy

### Unit Tests

**Easy AI:**
- Returns valid empty position
- Returns None on full board
- Different moves on multiple calls (randomness)

**Normal AI:**
- Takes winning move when available
- Blocks opponent winning move
- Prefers center over corners
- Prefers corners over edges

**Hard AI:**
- Never loses
- Always wins or draws
- Optimal opening moves
- Depth penalty working (prefers faster wins)

### Integration Tests

**Difficulty Levels:**
- Game creation with difficulty parameter
- Move responses use correct AI
- API returns difficulty in game state

### Performance Tests

**Hard AI Speed:**
- First move < 100ms
- Mid-game move < 50ms
- Late-game move < 10ms

---

## Future Enhancements

### 1. Adaptive Difficulty
AI adjusts based on player skill level

### 2. Hints System
Show player the optimal move (teaching mode)

### 3. Game Analysis
Post-game review of mistakes

### 4. AI Personality
Different "characters" with unique playing styles

### 5. Machine Learning
Train neural network to play (educational)

---

## Summary

| Level | Best For | Strategy | Complexity |
|-------|----------|----------|------------|
| **Easy** | Beginners, casual play | Random | Trivial |
| **Normal** | Intermediate players | Win/Block heuristics | Simple |
| **Hard** | Challenge seekers | Minimax perfection | Advanced |

**Recommendation:** Implement all three levels, default to "Easy" for best user experience.
