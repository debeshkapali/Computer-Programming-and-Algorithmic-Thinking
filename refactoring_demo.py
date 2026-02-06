"""
============================================================================
CODE REFACTORING DEMONSTRATION
============================================================================

WHAT IS REFACTORING?
--------------------
Refactoring means IMPROVING code without changing what it does.
It's like cleaning up a messy room — the room is still a room,
it still has the same furniture, but now everything is organized,
easy to find, and pleasant to work with.

WHY REFACTOR?
-------------
Code that works but is messy has serious problems:
    - Hard to understand (wastes time for anyone reading it)
    - Hard to test (can't check parts independently)
    - Hard to change (one change might break everything)
    - Hard to reuse (tightly coupled to specific use cases)
    - Bugs are easy to introduce and hard to find

Clean code is:
    - Easy to understand (clear purpose, good names)
    - Easy to test (each part can be tested alone)
    - Easy to change (modifications are localized)
    - Easy to reuse (components work independently)
    - Bugs are harder to introduce and easier to spot

WHAT THIS DEMONSTRATION SHOWS:
------------------------------
We'll build the SAME text analyzer in two different ways:

    BEFORE: Messy, poorly structured code with all the problems
    AFTER:  Clean, well-organized code that's easy to work with

We'll demonstrate understanding of:
    1. Memory layout and object lifecycle
    2. Reference aliasing issues
    3. Modular decomposition
    4. Separation of concerns
    5. Clean abstractions

============================================================================
"""


# ============================================================================
# BEFORE: POORLY STRUCTURED CODE
# ============================================================================

"""
PROBLEMS IN THIS VERSION:
-------------------------
1. GLOBAL STATE
   - Variables live forever in global scope
   - Can't run multiple analyses at once
   - Memory never gets cleaned up
   - Hard to test (tests interfere with each other)

2. NO SEPARATION OF CONCERNS
   - One giant function does everything
   - Can't reuse parts (text cleaning, counting, sorting mixed together)
   - Hard to test individual pieces

3. POOR MEMORY MANAGEMENT
   - Unnecessary data copies waste memory
   - No control over object lifecycle
   - Data structures referenced from multiple places (aliasing)

4. NO ABSTRACTION
   - Everything exposed, nothing hidden
   - Internal details mixed with interface
   - Can't change implementation without breaking users

5. TIGHT COUPLING
   - Everything depends on everything else
   - Can't use one part without the others
   - Changes ripple through entire codebase
"""

# ⚠️ GLOBAL VARIABLES — BAD!
# These live FOREVER in memory, even after we're done with them
word_list = []        # Stores all words (even duplicates!) — memory waste
freq_map = {}         # Word frequencies
total_words = 0       # Total word count
unique_words = 0      # Unique word count
sorted_results = []   # Sorted word-frequency pairs


def analyze_text_bad(text):
    """
    A monolithic function that does EVERYTHING at once.
    
    This is how beginners often write code — it "works" but has
    many hidden problems that make it unmaintainable.
    """
    # Access global variables — anyone can modify these from anywhere!
    global word_list, freq_map, total_words, unique_words, sorted_results
    
    # === PROBLEM 1: EVERYTHING MIXED TOGETHER ===
    # Text cleaning, counting, sorting, and display all in one function
    # Can't reuse the text cleaning part for another project
    # Can't test the counting logic separately
    
    # Clean the text (inline, can't reuse)
    text = text.lower()  # Lowercase
    # Remove punctuation one character at a time (inefficient)
    cleaned = ""
    for char in text:
        if char.isalpha() or char == " ":
            cleaned += char
    
    # Split into words
    words = cleaned.split()
    
    # === PROBLEM 2: UNNECESSARY MEMORY WASTE ===
    # We create a FULL COPY of all words, even though we only need counts
    # If text has 1 million words, we store all 1 million even though
    # we might only have 10,000 unique words
    word_list = words[:]  # Full copy — wastes memory!
    total_words = len(words)
    
    # === PROBLEM 3: INEFFICIENT ALGORITHM ===
    # We use if-else instead of .get() — more verbose, same result
    for w in words:
        if w in freq_map:
            freq_map[w] = freq_map[w] + 1
        else:
            freq_map[w] = 1
    
    unique_words = len(freq_map)
    
    # === PROBLEM 4: MANUAL SORTING (INEFFICIENT) ===
    # We build the list of tuples manually
    sorted_results = []
    for word in freq_map:
        sorted_results.append((freq_map[word], word))
    
    # Bubble sort — O(n²) — very slow for large data!
    # Python's built-in sort is O(n log n) and much faster
    n = len(sorted_results)
    for i in range(n):
        for j in range(n - 1):
            # If current is smaller than next, swap them
            if sorted_results[j][0] < sorted_results[j + 1][0]:
                # Manual swap using temporary variable
                temp = sorted_results[j]
                sorted_results[j] = sorted_results[j + 1]
                sorted_results[j + 1] = temp
    
    # === PROBLEM 5: MIXING LOGIC WITH DISPLAY ===
    # The function does computation AND prints results
    # Can't use this function if you want the data without printing
    print("Total words:", total_words)
    print("Unique words:", unique_words)


def get_word_frequency_bad(word):
    """
    Get frequency of a word.
    
    PROBLEMS:
    - Tightly coupled to analyze_text_bad() — must call that first
    - Uses global state — fragile and error-prone
    - Can't work with multiple text analyses simultaneously
    """
    global freq_map
    if word in freq_map:
        return freq_map[word]
    else:
        return 0


def get_top_words_bad(k):
    """
    Get top K words.
    
    PROBLEMS:
    - Depends on global sorted_results
    - Can't work if analyze_text_bad() wasn't called first
    - No way to know if data is stale or fresh
    """
    global sorted_results
    return sorted_results[:k]


# === MEMORY LAYOUT PROBLEMS ===
"""
With the BAD version:

GLOBAL NAMESPACE (lives forever):
    word_list = [1 million words...]      ← Never garbage collected!
    freq_map = {10,000 entries...}        ← Lives forever even after we're done
    sorted_results = [10,000 tuples...]   ← Can't free this memory
    
If you analyze 10 different texts, all 10 sets of data stay in memory forever.
Memory usage grows and grows and never gets cleaned up.

REFERENCE ALIASING PROBLEM:
    Anyone can modify freq_map from anywhere:
        freq_map["python"] = 999999  ← Corrupts our data!
    No protection, no encapsulation.
"""


# ============================================================================
# AFTER: WELL-STRUCTURED, CLEAN CODE
# ============================================================================

"""
IMPROVEMENTS IN THIS VERSION:
-----------------------------
1. CLASS-BASED DESIGN
   - Encapsulation: internal state is private
   - Multiple instances: can analyze multiple texts simultaneously
   - Automatic cleanup: when analyzer is deleted, memory is freed

2. SEPARATION OF CONCERNS
   - Each class has ONE clear responsibility
   - TextCleaner: only cleans text
   - WordCounter: only counts frequencies
   - TextAnalyzer: only orchestrates the analysis

3. PROPER MEMORY MANAGEMENT
   - No unnecessary copies
   - Clear object lifecycle (create → use → destroy)
   - Python's garbage collector can reclaim memory when done

4. CLEAN ABSTRACTIONS
   - Private implementation details (prefixed with _)
   - Public interface is clear and minimal
   - Can change internals without affecting users

5. MODULAR DECOMPOSITION
   - Each component is independent
   - Easy to test each part separately
   - Easy to reuse components in other projects
"""


class TextCleaner:
    """
    Handles ONLY text cleaning and normalization.
    
    SINGLE RESPONSIBILITY PRINCIPLE:
        This class does ONE thing: clean text.
        It doesn't count words, doesn't analyze, just cleans.
    
    REUSABILITY:
        Because it's focused, you can use this in ANY project
        that needs text cleaning, not just this analyzer.
    
    TESTABILITY:
        You can test the cleaning logic independently:
        input = "Hello, World!"
        expected = ["hello", "world"]
        actual = TextCleaner.clean(input)
        assert expected == actual
    """
    
    @staticmethod
    def clean(text):
        """
        Clean and normalize text into a list of words.
        
        Steps:
            1. Lowercase for case-insensitive analysis
            2. Keep only letters and spaces
            3. Split into individual words
        
        Args:
            text: Raw text string
        
        Returns:
            List of clean, lowercase words
        
        This is a STATIC METHOD — doesn't need instance state.
        Perfect for utility functions like this.
        """
        # Step 1: Lowercase
        text = text.lower()
        
        # Step 2: Keep only letters and spaces
        cleaned = ""
        for char in text:
            if char.isalpha() or char.isspace():
                cleaned += char
        
        # Step 3: Split and filter empty strings
        words = cleaned.split()
        
        return words


class WordCounter:
    """
    Manages word frequency counting.
    
    ENCAPSULATION:
        The internal dictionary (_frequencies) is PRIVATE (note the _ prefix).
        Users can't directly modify it — they must use our methods.
        This protects our data from accidental corruption.
    
    OBJECT LIFECYCLE:
        When you create a WordCounter, it gets its own fresh dictionary.
        When you're done with it and delete it, Python can garbage collect it.
        No lingering global state!
    
    CLEAN INTERFACE:
        Users don't need to know we use a dictionary internally.
        We could change to a different data structure (array, tree, etc.)
        and users wouldn't need to change their code at all.
    """
    
    def __init__(self):
        """
        Create a new word counter with empty state.
        
        The _ prefix on _frequencies means "private — don't touch from outside"
        This is a Python convention for encapsulation.
        """
        self._frequencies = {}  # Private dictionary
        self._total_words = 0
    
    def add_word(self, word):
        """
        Count one occurrence of a word.
        
        MEMORY EFFICIENCY:
            We DON'T store the word multiple times.
            We just increment a counter — O(1) space per unique word.
        
        TIME COMPLEXITY:
            O(1) — hash table lookup and update
        """
        # Use .get() with default 0 — cleaner than if-else
        self._frequencies[word] = self._frequencies.get(word, 0) + 1
        self._total_words += 1
    
    def add_words(self, words):
        """
        Count multiple words at once.
        
        This is more efficient than calling add_word() in a loop from outside,
        because we avoid repeated function call overhead.
        """
        for word in words:
            self.add_word(word)
    
    def get_frequency(self, word):
        """
        Get the count for a specific word.
        
        CONTROLLED ACCESS:
            Users ask for data through this method.
            They can't directly modify _frequencies.
        """
        return self._frequencies.get(word, 0)
    
    def get_all_frequencies(self):
        """
        Return a COPY of the frequency dictionary.
        
        DEFENSIVE COPYING:
            We return a COPY, not the original dictionary.
            Why? If we returned self._frequencies directly, users could do:
                freqs = counter.get_all_frequencies()
                freqs["python"] = 999999  ← This would corrupt our data!
            
            By returning a copy, they can modify THEIR copy all they want,
            but our internal data stays safe.
        
        This is a key concept in PREVENTING REFERENCE ALIASING bugs.
        """
        return self._frequencies.copy()
    
    @property
    def total_words(self):
        """
        A PROPERTY — looks like an attribute, acts like a method.
        
        This is read-only — users can READ it but not SET it.
        This prevents: counter.total_words = 9999  ← Not allowed!
        """
        return self._total_words
    
    @property
    def unique_words(self):
        """Number of unique words counted."""
        return len(self._frequencies)


class TextAnalyzer:
    """
    The main analyzer that ORCHESTRATES the analysis.
    
    COMPOSITION OVER INHERITANCE:
        Instead of inheriting from WordCounter and TextCleaner,
        we CREATE instances of them and USE them.
        This is more flexible and easier to understand.
    
    SEPARATION OF CONCERNS:
        This class doesn't DO the cleaning or counting itself.
        It DELEGATES to the appropriate component:
            - Need text cleaned? Ask TextCleaner
            - Need words counted? Ask WordCounter
        Each part does what it's best at.
    
    TESTABILITY:
        We can test this class by passing in MOCK components.
        Example: pass a fake WordCounter to test without real counting.
    """
    
    def __init__(self):
        """
        Create a new analyzer with fresh components.
        
        OBJECT LIFECYCLE:
            Each TextAnalyzer instance gets its own TextCleaner and WordCounter.
            They live as long as the analyzer lives.
            When analyzer is deleted, they get deleted too (garbage collected).
        """
        self.cleaner = TextCleaner()
        self.counter = WordCounter()
        self._sorted_words = None  # Computed lazily (only when needed)
    
    def analyze(self, text):
        """
        Process text and build frequency data.
        
        CLEAR FLOW:
            Step 1: Clean the text (delegate to TextCleaner)
            Step 2: Count the words (delegate to WordCounter)
            Step 3: Done!
        
        LAZY COMPUTATION:
            We DON'T sort here. Sorting is expensive (O(n log n)).
            We only sort when someone actually asks for top words.
            This is called "lazy evaluation" — don't do work until needed.
        """
        # Step 1: Clean
        words = self.cleaner.clean(text)
        
        # Step 2: Count
        self.counter.add_words(words)
        
        # Reset sorted cache (will be recomputed if needed)
        self._sorted_words = None
    
    def get_word_frequency(self, word):
        """
        Get frequency of a specific word.
        
        DELEGATION:
            We don't handle this ourselves.
            We ask the WordCounter — it knows how to do this.
        """
        cleaned_word = word.lower().strip()
        return self.counter.get_frequency(cleaned_word)
    
    def get_top_k_words(self, k=5):
        """
        Get the K most frequent words.
        
        LAZY EVALUATION:
            We only sort if:
                1. We haven't sorted yet (_sorted_words is None), OR
                2. The data changed (new analysis was run)
            
            If someone calls this 10 times with the same data,
            we only sort ONCE and reuse the cached result.
        
        EFFICIENT ALGORITHM:
            We use Python's built-in sort (Timsort) — O(n log n)
            Much faster than our bubble sort in the BAD version!
        """
        # Lazy sorting — only sort if needed
        if self._sorted_words is None:
            # Get all frequencies
            freq_dict = self.counter.get_all_frequencies()
            
            # Convert to list of (frequency, word) tuples
            freq_list = [(freq, word) for word, freq in freq_dict.items()]
            
            # Sort using Python's built-in sort (Timsort — very fast!)
            freq_list.sort(reverse=True)  # Highest frequency first
            
            # Cache the result
            self._sorted_words = freq_list
        
        # Return top K
        return self._sorted_words[:k]
    
    def get_statistics(self):
        """
        Get overall statistics about the analyzed text.
        
        CLEAN INTERFACE:
            Returns a dictionary with named values.
            Much clearer than returning a tuple like (100, 50, 0.5).
        """
        total = self.counter.total_words
        unique = self.counter.unique_words
        richness = unique / total if total > 0 else 0.0
        
        return {
            "total_words": total,
            "unique_words": unique,
            "vocabulary_richness": richness
        }


# === MEMORY LAYOUT BENEFITS ===
"""
With the CLEAN version:

Instance 1: analyzer1 = TextAnalyzer()
    analyzer1.counter._frequencies = {...}  ← Lives only while analyzer1 exists
    
Instance 2: analyzer2 = TextAnalyzer()
    analyzer2.counter._frequencies = {...}  ← Completely separate from analyzer1

When done:
    del analyzer1  ← Python garbage collects all its internal data
    del analyzer2  ← Same here
    
Memory is automatically cleaned up when you're done!

NO REFERENCE ALIASING:
    Users can't do: analyzer.counter._frequencies["python"] = 999
    Because _frequencies is private (by convention).
    If they try to modify data, they must go through our controlled methods,
    which can validate and protect the data.
"""


# ============================================================================
# SIDE-BY-SIDE COMPARISON DEMONSTRATION
# ============================================================================

def demonstrate_refactoring():
    """
    Show both versions working and compare them.
    """
    print("=" * 70)
    print("  CODE REFACTORING DEMONSTRATION")
    print("=" * 70)
    
    sample_text = """
    Python is great. Python is powerful. Python is used for data science.
    Many people love Python. Learning Python is fun. Python makes programming easy.
    """
    
    # ========================================================================
    # BEFORE: Using the BAD version
    # ========================================================================
    print("\n" + "─" * 70)
    print("  BEFORE: Poorly Structured Code")
    print("─" * 70)
    print("\n  Running analysis with GLOBAL STATE version...\n")
    
    analyze_text_bad(sample_text)
    
    print(f"\n  Looking up word 'python':")
    freq = get_word_frequency_bad("python")
    print(f"    → Appears {freq} times")
    
    print(f"\n  Top 3 words:")
    top_3 = get_top_words_bad(3)
    for i, (freq, word) in enumerate(top_3, 1):
        print(f"    {i}. '{word}' - {freq} times")
    
    # Show the problem with global state
    print(f"\n  ⚠️ PROBLEM: Global state persists forever")
    print(f"  Memory usage: freq_map still holds {len(freq_map)} entries")
    print(f"  Memory usage: word_list still holds {len(word_list)} words")
    print(f"  These will NEVER be freed automatically!")
    
    # Show the problem with multiple analyses
    print(f"\n  ⚠️ PROBLEM: Can't analyze multiple texts simultaneously")
    print(f"  If we analyze another text, it OVERWRITES the previous results")
    print(f"  We can't compare two texts or work with both at once")
    
    # ========================================================================
    # AFTER: Using the CLEAN version
    # ========================================================================
    print("\n\n" + "─" * 70)
    print("  AFTER: Well-Structured Code")
    print("─" * 70)
    print("\n  Running analysis with CLASS-BASED version...\n")
    
    analyzer = TextAnalyzer()
    analyzer.analyze(sample_text)
    
    stats = analyzer.get_statistics()
    print(f"  Total words:          {stats['total_words']}")
    print(f"  Unique words:         {stats['unique_words']}")
    print(f"  Vocabulary richness:  {stats['vocabulary_richness']:.2%}")
    
    print(f"\n  Looking up word 'python':")
    freq = analyzer.get_word_frequency("python")
    print(f"    → Appears {freq} times")
    
    print(f"\n  Top 3 words:")
    top_3 = analyzer.get_top_k_words(3)
    for i, (freq, word) in enumerate(top_3, 1):
        print(f"    {i}. '{word}' - {freq} times")
    
    # Show the benefits
    print(f"\n  ✅ BENEFIT: Clean memory management")
    print(f"  When we delete the analyzer, all memory is freed:")
    print(f"    del analyzer  ← Python garbage collects everything")
    
    print(f"\n  ✅ BENEFIT: Multiple analyses work independently")
    print(f"  We can create multiple analyzers:")
    
    analyzer1 = TextAnalyzer()
    analyzer1.analyze("Python Python Python")
    
    analyzer2 = TextAnalyzer()
    analyzer2.analyze("Java Java JavaScript")
    
    print(f"\n    Analyzer 1 top word: {analyzer1.get_top_k_words(1)[0]}")
    print(f"    Analyzer 2 top word: {analyzer2.get_top_k_words(1)[0]}")
    print(f"    ✓ Both work independently without interfering!")
    
    # ========================================================================
    # KEY IMPROVEMENTS SUMMARY
    # ========================================================================
    print("\n\n" + "=" * 70)
    print("  KEY IMPROVEMENTS EXPLAINED")
    print("=" * 70)
    
    print("""
1. MEMORY LAYOUT & OBJECT LIFECYCLE
   ───────────────────────────────────────────────────────────────
   BEFORE:
       Global variables live FOREVER in memory.
       word_list = [all words...]      ← Never freed
       freq_map = {frequencies...}     ← Never freed
       If you analyze 100 texts, memory grows 100x!
   
   AFTER:
       Each analyzer instance has its OWN data.
       When analyzer is deleted, Python frees ALL its memory.
       Memory usage is controlled and predictable.

2. REFERENCE ALIASING
   ───────────────────────────────────────────────────────────────
   BEFORE:
       Global freq_map can be modified from ANYWHERE:
           freq_map["python"] = 999999  ← Corruption!
       No protection against accidental changes.
   
   AFTER:
       _frequencies is PRIVATE (note the _ prefix).
       get_all_frequencies() returns a COPY, not the original.
       Users can't accidentally corrupt internal data.

3. MODULAR DECOMPOSITION
   ───────────────────────────────────────────────────────────────
   BEFORE:
       One giant analyze_text_bad() function does EVERYTHING.
       Can't reuse text cleaning without the whole analysis.
       Can't test counting logic separately.
   
   AFTER:
       TextCleaner: Does ONLY text cleaning
       WordCounter: Does ONLY frequency counting
       TextAnalyzer: Orchestrates the components
       Each part is independent, reusable, and testable.

4. SEPARATION OF CONCERNS
   ───────────────────────────────────────────────────────────────
   BEFORE:
       analyze_text_bad() mixes:
           - Text preprocessing
           - Frequency counting
           - Sorting
           - Display/printing
       Changing one aspect requires touching everything.
   
   AFTER:
       Each class has ONE clear responsibility.
       TextCleaner knows nothing about counting.
       WordCounter knows nothing about sorting.
       Each can be changed independently.

5. CLEAN ABSTRACTIONS
   ───────────────────────────────────────────────────────────────
   BEFORE:
       No abstraction — everything is exposed.
       Internal implementation details are visible.
       Can't change how counting works without breaking users.
   
   AFTER:
       Private details (like _frequencies) are hidden.
       Public interface is minimal and clear.
       We can change the internal dictionary to a different
       data structure and users won't need to change their code.

6. ALGORITHM EFFICIENCY
   ───────────────────────────────────────────────────────────────
   BEFORE:
       Bubble sort: O(n²) — very slow!
       Manual tuple building: verbose and error-prone
   
   AFTER:
       Python's built-in sort: O(n log n) — much faster!
       List comprehension: concise and clear
       Lazy evaluation: only sort when needed

7. TESTABILITY
   ───────────────────────────────────────────────────────────────
   BEFORE:
       Can't test parts independently.
       Tests interfere with each other (shared global state).
       Must run the entire analysis to test any part.
   
   AFTER:
       Each component can be tested ALONE:
           - Test TextCleaner.clean() separately
           - Test WordCounter.add_word() separately
           - Test TextAnalyzer with mock components
       Tests are isolated and don't interfere.
    """)
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    demonstrate_refactoring()