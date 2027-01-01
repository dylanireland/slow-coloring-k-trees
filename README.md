# Slow coloring of k-trees and of claw-free graphs

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.07336](https://hexagonmath.org/2612.07336).

The paper is [paper.tex](paper.tex) in this repository. It shows that a conjecture of T. Mahoney, G. J. Puleo and
D. B. West about a coloring game is false, and it proves three newer conjectures of T. Mahoney and J. Rose IV
about the same game.

## The game

Two players, Lister and Painter, play on a graph: dots, some of them joined by lines. In every round Lister marks
some of the dots that have no color yet and gets one point for each mark. Painter then colors some of the marked
dots, but no two that are joined by a line. The marks are erased and the next round begins. The game ends when all
dots are colored. The value of the graph is the number of points that Lister gets when both play as well as
possible.

## What was asked

A k-tree starts as k dots that are all joined to each other. After that, new dots are added one at a time, each
joined to exactly k old dots that are all joined to each other. For k = 1 these are the trees.

Mahoney, Puleo and West [1] proved that among all trees with n dots the star has the lowest value and the path the
highest. They conjectured that the same holds for k-trees: a star-like one should have the lowest value and a
path-like one the highest. The star-like k-tree has k centers that are joined to each other and to all other dots.
In the path-like one the dots stand in a row, and two dots are joined if they are at most k steps apart.

## The answer

Both halves are false for every k from 2 on. The smallest case has five dots:

<p align="center">
  <img src="five-dots.svg" width="560" alt="The two 2-trees with five dots. The star-like one has value 10, the path-like one has value 9.">
</p>

These are the only two 2-trees with five dots, and they are in the wrong order: the star-like one is worth 10
points and the path-like one 9. The same happens for every k from 2 on with k + 3 dots. This already follows from
theorems in the paper that made the conjecture.

Leaving out small graphs does not save the conjecture. The paper shows for every k from 2 on that each half
fails for infinitely many numbers of dots.

## A second result

A proper coloring gives different numbers to joined dots. The chromatic sum of a graph is the smallest possible
total of the numbers 1, 2, 3, ... in such a coloring. Lister always gets at least this many points by marking
everything in every round. A graph is claw-free if no dot has three neighbors of which no two are joined. The paper
proves that on claw-free graphs Lister cannot do better: the value is the chromatic sum.

The squares of a chessboard, joined when a rook can move from one to the other, form a claw-free graph. This is
why the theorem proves Conjectures 3.10, 3.11 and 3.12 of Mahoney and Rose [2] on rook graphs.

## Check it

    python3 verify.py

This needs Python 3.8 or later, no other packages and about ten seconds. The last line has to be CONFIRMED. The
program computes the values from the rules of the game alone, by trying every move of both players. It checks the
small cases, not the proofs for all k.

    python3 second_check.py

This checks the main points again with other methods and without code from verify.py. It also plays Painter's
strategies from the proofs.

| File | What it is |
| --- | --- |
| [verify.py](verify.py), [second_check.py](second_check.py) | the two checks |
| [ktrees.json](ktrees.json) | the k-trees with up to 9 dots for k = 2 to 6, and with 10 dots for k = 4, 5, 6 |
| [table.json](table.json) | the numbers of Table 1 of the paper |
| [search](search) | the C programs behind Table 1 and the other larger computations, with their output |

The programs in the folder search need a C compiler and [nauty](https://pallini.di.uniroma1.it). `sh run.sh` in
that folder runs them in about three minutes and prints what is in [output.txt](search/output.txt).

## What stays open

- Is the value of a k-tree with n dots always at most (k + 2)n/2? This is what is left of the upper half.
- Which k-trees have the lowest value? For k = 2 the lowest value is now known: B. Zuo and X. Luo [5] found it when
  n - 2 is not a triangular number (1, 3, 6, 10, ...), and M. Agarwal [6] for all n.

The paper also asked whether the bound (k + 2)n/2 holds for all k-degenerate graphs. The project AFTD [7] has shown
that it does not, for every k from 2 on.

## Credits

The game, the conjecture and several facts used here are due to Mahoney, Puleo and West [1]. The formula for the
path-like graphs was proved by J. Graves [3], and the proof for claw-free graphs is a variant of the argument of
Graves. Mahoney and Rose [2] proved their conjectures for boards with at most three rows. They also noted the chromatic
sum of the full board, and the project AFTD [4] has a formal proof of the chromatic sum in Conjecture 3.11. The
paper has the full list of references.

This repository went public on December 24, 2026. Other proofs of the theorem on claw-free graphs and of the three
conjectures, with formalizations in Lean, were published by Y. Huang [8] later on the same day and by M. Eucaristo [9]
on December 26.

The examples, the proofs, the programs and the text were made with generative AI tools under the author's
direction. The author takes full responsibility for the contents.

1. T. Mahoney, G. J. Puleo and D. B. West, [Online sum-paintability: the slow-coloring
   game](https://arxiv.org/abs/1507.06513), *Discrete Mathematics* 341 (2018), 1084-1093. The conjecture is
   Conjecture 1.11 in version 2 on arXiv.
2. T. Mahoney and J. Rose IV, [Slow coloring of Ferrers rook graphs](https://arxiv.org/abs/2612.32287), preprint,
   2026.
3. J. Graves, [The slow-coloring game on path power graphs](https://etd.auburn.edu/handle/10415/8443), master's
   thesis, Auburn University, 2022.
4. [AFTD](https://github.com/rainwangphy/aftd-platform), Auto-Formalizing Theoretical Domains, 2026.
5. B. Zuo and X. Luo, [Minimum slow-coloring cost of 2-trees at nontriangular
   offsets](https://github.com/AlexZander-666/slow-coloring-2-trees), December 27, 2026.
6. M. Agarwal, [The minimum slow-coloring score of a 2-tree](https://github.com/lostden/slow-coloring-two-trees),
   December 29, 2026.
7. AFTD, [Slow coloring of k-degenerate graphs can cost more than (k+2)n/2 for every k >=
   2](https://github.com/rainwangphy/aftd-platform/blob/f1ba6b8db11e3df85d11c00d21c61e5ce2910eb3/web/blog/2026-12-27-op-4562-3.json),
   December 27, 2026.
8. Y. Huang (GitHub user alvinhhh), [When slow coloring costs exactly the chromatic
   sum](https://github.com/alvinhhh/solved-conjectures/tree/main/results/slow-coloring), December 24, 2026.
9. M. Eucaristo, [Slow coloring costs exactly the chromatic sum on claw-free
   graphs](https://github.com/Matthew-Eucaristo/math-problems/tree/HEAD/problems/slow-claw-free), December 26, 2026.

## License and citation

Programs: MIT License. Paper, text, picture and data: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
