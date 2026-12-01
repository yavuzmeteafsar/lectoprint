FULL = {
    "dfa": dict(
        defs=[
            ("Define a deterministic finite automaton (DFA).",
             "A 5-tuple (Q, Σ, δ, q<sub>0</sub>, F) with a <b>finite set of states</b> Q, an <b>input alphabet</b> Σ, a <b>total</b> transition function δ : Q × Σ → Q, a <b>start state</b> q<sub>0</sub> ∈ Q and <b>accepting states</b> F ⊆ Q. The key word is total: it is what makes the machine deterministic (p.1)."),
            ("What is the extended transition function δ̂, and when does a DFA accept w?",
             "δ̂ runs δ over a whole string: δ̂(q, ε) = q and δ̂(q, wa) = δ(δ̂(q, w), a). The DFA accepts w exactly when <b>δ̂(q<sub>0</sub>, w) ∈ F</b>, i.e. the single run ends in an accepting state (p.1)."),
            ("What does it mean that the transition function of a DFA is total?",
             "δ is defined for <b>every</b> (state, symbol) pair and gives <b>exactly one</b> next state. There are no missing moves and no choices, so the run on any input is unique (p.1)."),
            ("Which language does a DFA with F = ∅ recognise?",
             "The <b>empty language ∅</b>. Every run ends somewhere, but never in an accepting state, so not even ε is accepted (p.1)."),
        ],
        tf=[
            ("A DFA can have a state with no transition on some input symbol.", False,
             "δ is total, so every state has exactly one move for every symbol. A state with a missing move is allowed only in an NFA (p.1)."),
            ("The start state q<sub>0</sub> must be an element of Q.", True,
             "The 5-tuple requires q<sub>0</sub> ∈ Q; the run has to begin in one of the machine's own states (p.1)."),
            ("A DFA with F = ∅ accepts the empty string ε.", False,
             "It accepts nothing. ε is accepted only when q<sub>0</sub> ∈ F, and with F = ∅ that is impossible (p.1)."),
        ],
        mc=[
            ("δ̂(q, ε) is equal to…", ["q<sub>0</sub>", "q", "∅", "F"], "b",
             "Reading nothing does not move the machine, so it stays in q. q<sub>0</sub> is the trap: δ̂ starts from the state it is given, not always from the start state (p.1)."),
            ("What is the type of a DFA's transition function?", ["Q × Σ → P(Q)", "Q × Σ → Q", "Q → Σ", "Σ → Q"], "b",
             "One state and one symbol give one state. Q × Σ → P(Q) is the NFA's type, the most common mix-up here (p.1)."),
            ("A DFA accepts w exactly when…", ["some run on w ends in F", "δ̂(q<sub>0</sub>, w) ∈ F", "the run visits every accepting state", "w contains a symbol of F"], "b",
             "A DFA has a single run, so acceptance is just where that run ends. \"Some run\" is the NFA condition and makes no sense with only one run (p.1)."),
        ],
    ),
    "nfa": dict(
        defs=[
            ("Define a nondeterministic finite automaton (NFA).",
             "A 5-tuple (Q, Σ, δ, q<sub>0</sub>, F) like a DFA, except that δ : Q × Σ → <b>P(Q)</b>: a state and a symbol give a <b>set</b> of next states, possibly empty (p.2)."),
            ("When does an NFA accept a string w?",
             "When <b>at least one</b> run on w ends in a state of F. Runs that die or end elsewhere do not matter as long as one run succeeds (p.2)."),
            ("What happens to a run of an NFA when δ(q, a) = ∅?",
             "That run <b>dies</b>: it has nowhere to go. The string is rejected only if <b>every</b> run dies or ends outside F (p.2)."),
            ("What is the role of the self-loop on q<sub>0</sub> in the \"ends in 01\" NFA?",
             "It <b>absorbs any prefix</b>. Because q<sub>0</sub> can always stay put, the NFA can wait and guess at any point that the final 01 starts there (p.2)."),
        ],
        tf=[
            ("In an NFA, δ(q, a) may be the empty set.", True,
             "δ maps into P(Q), and ∅ ∈ P(Q). It means the run that is in q dies on a (p.2)."),
            ("An NFA rejects w as soon as one of its runs on w gets stuck.", False,
             "One stuck run proves nothing. The NFA rejects only if no run ends in F; a single accepting run is enough to accept (p.2)."),
            ("In the \"ends in 01\" NFA, q<sub>2</sub> has transitions on both 0 and 1.", False,
             "q<sub>2</sub> has no moves at all. Any further symbol kills that run, which is right: the string would no longer end in 01 (p.2)."),
        ],
        mc=[
            ("After reading a single 0, which states can the \"ends in 01\" NFA be in?", ["{q0}", "{q1}", "{q0, q1}", "{q0, q1, q2}"], "c",
             "q<sub>0</sub> –0→ q<sub>0</sub> by the loop and q<sub>0</sub> –0→ q<sub>1</sub> by the guess. {q1} forgets that the loop keeps q<sub>0</sub> alive (p.2)."),
            ("Which string does the \"ends in 01\" NFA reject?", ["01", "1101", "0001", "010"], "d",
             "010 ends in 10, so no run can finish in q<sub>2</sub>. The other three all end in 01 (p.2)."),
            ("A run is in q<sub>1</sub> and reads 0. What happens to it?", ["it returns to q0", "it moves to q2", "it dies", "it stays in q1"], "c",
             "q<sub>1</sub> has no move on 0, so this run ends. Returning to q<sub>0</sub> is DFA-style thinking: other runs, not this one, keep q<sub>0</sub> alive (p.2)."),
        ],
    ),
    "subset": dict(
        defs=[
            ("Define the subset construction.",
             "It builds a DFA from an NFA whose states are <b>sets of NFA states</b>: start {q<sub>0</sub>}, δ<sub>D</sub>(S, a) = <b>∪<sub>p∈S</sub> δ<sub>N</sub>(p, a)</b>, accepting when S ∩ F<sub>N</sub> ≠ ∅ (p.3)."),
            ("When is a state S of the constructed DFA accepting?",
             "When <b>S ∩ F<sub>N</sub> ≠ ∅</b>: if the NFA could be in an accepting state, one of its runs accepts, so the DFA must accept too (p.3)."),
            ("Define ε-closure(q).",
             "The set of states reachable from q using <b>only ε-moves</b>, <b>q included</b>, because zero moves are allowed (p.4)."),
            ("How does the subset construction change for an ε-NFA?",
             "The start state becomes <b>ε-closure(q<sub>0</sub>)</b>, and every move is followed by a closure: δ<sub>D</sub>(S, a) = ε-closure(∪<sub>p∈S</sub> δ<sub>N</sub>(p, a)) (p.4)."),
        ],
        tf=[
            ("In Example 2, δ<sub>D</sub>({q<sub>0</sub>, q<sub>1</sub>}, 1) = {q<sub>0</sub>, q<sub>2</sub>}.", True,
             "δ<sub>N</sub>(q<sub>0</sub>, 1) ∪ δ<sub>N</sub>(q<sub>1</sub>, 1) = {q<sub>0</sub>} ∪ {q<sub>2</sub>} (p.3)."),
            ("The subset construction must list all 2<super>n</super> subsets as DFA states.", False,
             "Only subsets reachable from the start state are built. Example 2 gives 3 states, not 8; 2<super>n</super> is only an upper bound (p.3)."),
            ("For an ε-NFA, ε-closure is taken only once, at the start state.", False,
             "It is taken at the start and again after every move; otherwise states reachable by ε after a symbol are lost (p.4)."),
        ],
        mc=[
            ("In Example 2, δ<sub>D</sub>({q<sub>0</sub>, q<sub>2</sub>}, 0) is…", ["{q0}", "{q0, q1}", "{q1, q2}", "∅"], "b",
             "δ<sub>N</sub>(q<sub>0</sub>, 0) = {q<sub>0</sub>, q<sub>1</sub>} and δ<sub>N</sub>(q<sub>2</sub>, 0) = ∅. Choosing ∅ confuses q<sub>2</sub> having no moves with the whole set having none (p.3)."),
            ("Which set is NOT a state of D in Example 2?", ["{q0}", "{q0, q1}", "{q0, q2}", "{q1}"], "d",
             "q<sub>0</sub> loops on every symbol, so every reachable set contains it. {q1} exists only if all 2<super>3</super> subsets are listed (p.3)."),
            ("ε-closure(q) always contains…", ["q itself", "the start state q0", "an accepting state", "no state"], "a",
             "Zero ε-moves are allowed, so q reaches itself. The start state is a distractor: closure is about q, not about q<sub>0</sub> (p.4)."),
        ],
    ),
}

QUICK = {
    "automata": dict(
        defs=[
            ("Define a DFA.",
             "A 5-tuple (Q, Σ, δ, q<sub>0</sub>, F) whose transition function δ : Q × Σ → Q is <b>total</b>: exactly one next state for every state and symbol (p.1)."),
            ("When does an NFA accept a string w?",
             "When <b>at least one</b> run on w ends in F; other runs may die or end elsewhere (p.2)."),
        ],
        tf=[
            ("The transition function of a DFA returns a set of states.", False,
             "That is the NFA. A DFA's δ returns exactly one state; the NFA's δ returns a subset of Q (p.1–2)."),
            ("A DFA with F = ∅ accepts no strings at all.", True,
             "No run can end in an accepting state, ε included, so L(A) = ∅ (p.1)."),
        ],
        mc=[
            ("What is the type of an NFA's transition function?", ["Q × Σ → Q", "Q × Σ → P(Q)", "P(Q) × Σ → Q", "Q → Σ"], "b",
             "A state and a symbol give a set of states. Q × Σ → Q is the DFA's type (p.2)."),
            ("An NFA accepts w if…", ["every run on w ends in F", "some run on w ends in F", "no run on w dies", "the run visits every state"], "b",
             "One accepting run is enough. \"Every run\" is the classic trap: runs that die do not cause rejection (p.2)."),
        ],
    ),
    "subset": dict(
        defs=[
            ("Define the subset construction.",
             "A DFA whose states are <b>sets of NFA states</b>: start {q<sub>0</sub>}, δ<sub>D</sub>(S, a) = ∪<sub>p∈S</sub> δ<sub>N</sub>(p, a), accepting when S ∩ F<sub>N</sub> ≠ ∅ (p.3)."),
            ("When is a DFA state S accepting in the subset construction?",
             "When <b>S ∩ F<sub>N</sub> ≠ ∅</b>, because then at least one NFA run is in an accepting state (p.3)."),
        ],
        tf=[
            ("The subset construction always produces exactly 2<super>n</super> states.", False,
             "Only reachable subsets are built; the example gives 3 states, not 8 (p.3)."),
            ("For an NFA without ε-moves, the DFA starts in {q<sub>0</sub>}.", True,
             "The DFA begins with the set that holds only the NFA's start state (p.3)."),
        ],
        mc=[
            ("In the example, δ<sub>D</sub>({q<sub>0</sub>, q<sub>1</sub>}, 1) is…", ["{q0}", "{q2}", "{q0, q2}", "{q1, q2}"], "c",
             "{q<sub>0</sub>} ∪ {q<sub>2</sub>}. {q2} forgets that q<sub>0</sub> also moves on 1 (p.3)."),
            ("Which set is NOT a state of the DFA in the example?", ["{q0}", "{q0, q1}", "{q0, q2}", "{q1}"], "d",
             "Every reachable set contains q<sub>0</sub>, because q<sub>0</sub> loops on every symbol (p.3)."),
        ],
    ),
}
