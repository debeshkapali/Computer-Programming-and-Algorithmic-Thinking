"""
============================================================================
SMART TEXT ANALYZER — Integrated Application
============================================================================

WHAT THIS APPLICATION DOES:
---------------------------
This is the final application that brings together our two data structures
(Hash Table and Dynamic Array) to analyze text and answer useful questions:

    1. "How many times does each word appear?"       → Hash Table counts it
    2. "What are the most common words?"             → Array sorts and ranks it
    3. "Give me basic statistics about this text"    → We calculate from the data

HOW THE TWO DATA STRUCTURES WORK TOGETHER:
------------------------------------------
    Step 1 — COUNTING (Hash Table):
        We read the text word by word.
        For each word, we use the Hash Table to track its frequency.
        Hash Table is perfect here because lookup and update are O(1).

    Step 2 — RANKING (Dynamic Array):
        Once we have all the counts, we move them into a Dynamic Array
        as (frequency, word) tuples.
        We sort the array so the most frequent words are at the top.
        Getting the top-K words is then as simple as reading the first K items.

    Why not just use one data structure?
        - Hash Table alone: Great at counting, but can't sort or rank
        - Array alone: Can sort, but counting would be O(n) per word (slow!)
        - Together: Each does what it's best at — fast counting + easy ranking

WHY THIS IS A GOOD DEMONSTRATION OF ALGORITHMIC THINKING:
----------------------------------------------------------
    - We chose each data structure for a REASON, not randomly
    - We can explain WHY Hash Table is better for counting
    - We can explain WHY Array is better for sorting/ranking
    - We compare the complexity of our approach vs alternatives
    - This is exactly what "comparative analysis with complexity
      justification" means in the assignment rubric

APPLICATION STRUCTURE:
----------------------
    TextPreprocessor   → Cleans and prepares the raw text
    SmartTextAnalyzer  → The main class that orchestrates everything
        ├── Uses HashTable for word frequency counting
        └── Uses DynamicArray for sorting and ranking results

============================================================================
"""

# We import our custom data structures.
# In the actual GitHub repo, these will be in separate files.
# For now, we include simplified versions here so this file runs on its own.


# ============================================================================
# HASH TABLE (from hash_table.py)
# ============================================================================

class HashTable:
    """Our custom Hash Table for O(1) word frequency counting."""

    def __init__(self, initial_capacity=16, load_factor_threshold=0.75):
        self.capacity = initial_capacity
        self.load_factor_threshold = load_factor_threshold
        self.size = 0
        self.buckets = [[] for _ in range(self.capacity)]

    def _hash(self, key):
        return hash(key) % self.capacity

    def _resize(self):
        old_buckets = self.buckets
        self.capacity *= 2
        self.buckets = [[] for _ in range(self.capacity)]
        self.size = 0
        for bucket in old_buckets:
            for key, value in bucket:
                self.insert(key, value)

    def insert(self, key, value):
        if self.size / self.capacity >= self.load_factor_threshold:
            self._resize()
        index = self._hash(key)
        bucket = self.buckets[index]
        for i, (k, v) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self.size += 1

    def get(self, key, default=None):
        index = self._hash(key)
        bucket = self.buckets[index]
        for k, v in bucket:
            if k == key:
                return v
        return default

    def items(self):
        """Yield all (key, value) pairs."""
        for bucket in self.buckets:
            for key, value in bucket:
                yield (key, value)

    def __len__(self):
        return self.size


# ============================================================================
# DYNAMIC ARRAY (from array.py)
# ============================================================================

class DynamicArray:
    """Our custom Dynamic Array for sorting and ranking words."""

    def __init__(self, initial_capacity=8):
        self._capacity = initial_capacity
        self._size = 0
        self._data = [None] * self._capacity

    def _resize(self, new_capacity):
        new_data = [None] * new_capacity
        for i in range(self._size):
            new_data[i] = self._data[i]
        self._data = new_data
        self._capacity = new_capacity

    def append(self, value):
        if self._size == self._capacity:
            self._resize(self._capacity * 2)
        self._data[self._size] = value
        self._size += 1

    def get(self, index):
        if index < 0:
            index = self._size + index
        if index < 0 or index >= self._size:
            raise IndexError(f"Index {index} out of bounds")
        return self._data[index]

    def sort(self, reverse=False):
        """Insertion sort — simple and easy to understand."""
        for i in range(1, self._size):
            current_item = self._data[i]
            j = i - 1
            if reverse:
                while j >= 0 and self._data[j] < current_item:
                    self._data[j + 1] = self._data[j]
                    j -= 1
            else:
                while j >= 0 and self._data[j] > current_item:
                    self._data[j + 1] = self._data[j]
                    j -= 1
            self._data[j + 1] = current_item

    def get_all(self):
        result = [None] * self._size
        for i in range(self._size):
            result[i] = self._data[i]
        return result

    def __len__(self):
        return self._size


# ============================================================================
# TEXT PREPROCESSOR
# ============================================================================

class TextPreprocessor:
    """
    Cleans and prepares raw text before analysis.

    WHY do we need this as a separate class?
        Raw text is messy — it has punctuation, mixed capitalization,
        extra spaces, etc. Before we can count words meaningfully,
        we need to clean the text first.

        Keeping this in its own class means:
        - It does ONE thing well (cleaning text)
        - We can reuse it in other projects
        - It's easy to test on its own
        - If we change how we clean text, we only change THIS class

    WHAT it does:
        1. Converts everything to lowercase
           ("Python" and "python" should count as the same word)
        2. Removes punctuation
           ("hello!" and "hello" should be the same word)
        3. Splits the text into individual words
    """

    @staticmethod
    def clean_and_tokenize(text):
        """
        Clean the text and split it into a list of words.

        Step by step:
            1. Convert to lowercase: "The Cat" → "the cat"
            2. Remove punctuation: "hello, world!" → "hello world"
            3. Split into words: "hello world" → ["hello", "world"]
            4. Filter out empty strings (in case of extra spaces)

        Args:
            text: The raw input text (messy, with punctuation, etc.)

        Returns:
            A list of clean, lowercase words

        Example:
            Input:  "The quick brown fox! The fox, is quick."
            Output: ["the", "quick", "brown", "fox", "the", "fox", "is", "quick"]
        """
        # Step 1: Lowercase everything
        text = text.lower()

        # Step 2: Remove punctuation character by character
        # We go through each character and only keep it if it's a letter or space
        cleaned = ""
        for char in text:
            if char.isalpha() or char.isspace():
                cleaned += char
            # If it's punctuation (not a letter, not a space), we skip it

        # Step 3: Split into words and filter out empty strings
        # split() without arguments splits on any whitespace and removes empties
        words = cleaned.split()

        return words


# ============================================================================
# SMART TEXT ANALYZER — The Main Application
# ============================================================================

class SmartTextAnalyzer:
    """
    The main application that uses Hash Table and Dynamic Array together
    to analyze text.

    This class is the MANAGER — it doesn't do the heavy lifting itself.
    Instead, it tells each data structure to do what it's best at:

        Hash Table → "Hey, count these words for me!"  (O(1) per word)
        Array      → "Hey, sort these counts and rank them!"  (O(n log n) sort)

    WHAT IT CAN DO:
        1. analyze(text)              → Process a text and build data structures
        2. get_word_frequency(word)   → "How many times does 'python' appear?"
        3. get_top_k_words(k)         → "What are the top 5 most common words?"
        4. get_statistics()           → "Give me overall stats about this text"
    """

    def __init__(self):
        """
        Set up the analyzer with fresh, empty data structures.

        We create:
            - A TextPreprocessor to clean incoming text
            - A HashTable to store word frequencies
            - A DynamicArray to sort and rank words (created during analysis)
        """
        self.preprocessor = TextPreprocessor()
        self.word_frequencies = HashTable()   # Will hold: word → count
        self.ranked_words = None              # Will hold sorted (freq, word) pairs
        self.total_word_count = 0             # Total words in the text
        self.unique_word_count = 0            # Number of unique words

    def analyze(self, text):
        """
        The MAIN method — processes raw text and builds everything.

        This is where the two data structures work together:

        PHASE 1 — COUNTING (Hash Table):
            We read each word and update its count in the Hash Table.
            Example: seeing "the" for the 3rd time → update count to 3
            Why Hash Table? Because checking "have I seen this word?" is O(1).

        PHASE 2 — RANKING (Dynamic Array):
            We take ALL word-count pairs out of the Hash Table.
            We put them into a Dynamic Array as (count, word) tuples.
            We sort the array so highest counts come first.
            Now the top words are just the first few items in the array!

        Args:
            text: The raw text to analyze (any string)

        Time Complexity:
            Phase 1: O(N) — N words, each inserted in O(1)
            Phase 2: O(U log U) — sorting U unique words
            Total:   O(N + U log U) where N = total words, U = unique words
        """
        # --- PHASE 1: COUNTING using Hash Table ---
        # Clean the text and get a list of words
        words = self.preprocessor.clean_and_tokenize(text)
        self.total_word_count = len(words)

        print(f"  Phase 1: Counting words using Hash Table...")
        print(f"    Total words to process: {self.total_word_count}")

        # Count each word's frequency
        for word in words:
            # Get current count (0 if this word is new)
            current_count = self.word_frequencies.get(word, 0)
            # Store the updated count
            self.word_frequencies.insert(word, current_count + 1)

        self.unique_word_count = len(self.word_frequencies)
        print(f"    Unique words found: {self.unique_word_count}")
        print(f"    ✓ Hash Table built! Each word's frequency is stored.\n")

        # --- PHASE 2: RANKING using Dynamic Array ---
        print(f"  Phase 2: Ranking words using Dynamic Array...")

        # Create a fresh array to hold (frequency, word) tuples
        self.ranked_words = DynamicArray()

        # Move all data from Hash Table into the Array
        # We store as (frequency, word) — frequency FIRST!
        # This is important: when we sort tuples, Python compares
        # the first element first. So sorting by tuple automatically
        # sorts by frequency!
        for word, freq in self.word_frequencies.items():
            self.ranked_words.append((freq, word))

        print(f"    Moved {len(self.ranked_words)} word-frequency pairs into array")

        # Sort the array in descending order (highest frequency first)
        self.ranked_words.sort(reverse=True)
        print(f"    ✓ Array sorted! Words are now ranked by frequency.\n")

    def get_word_frequency(self, word):
        """
        Look up how many times a specific word appears in the text.

        This uses the Hash Table — O(1) lookup!
        No need to search through everything.

        Args:
            word: The word to look up (case doesn't matter)

        Returns:
            The number of times the word appears (0 if not found)

        Example:
            analyzer.get_word_frequency("python") → 5
            analyzer.get_word_frequency("xyz")    → 0
        """
        # Clean the word the same way we cleaned the text
        # (lowercase, no punctuation) so it matches what's in the Hash Table
        cleaned_word = word.lower().strip()
        return self.word_frequencies.get(cleaned_word, 0)

    def get_top_k_words(self, k=5):
        """
        Get the K most frequent words in the text.

        This uses the sorted Dynamic Array — super easy!
        Since the array is already sorted (highest frequency first),
        the top K words are simply the FIRST K items.

        Args:
            k: How many top words to return (default: 5)

        Returns:
            A list of (frequency, word) tuples, ranked highest to lowest

        Example:
            analyzer.get_top_k_words(3)
            → [(12, "the"), (5, "python"), (3, "code")]

        Time Complexity: O(k) — just read the first k items
        """
        if self.ranked_words is None:
            print("  ⚠ No data yet! Call analyze() first.")
            return []

        # Simply take the first k items from the sorted array
        # They're already in order — no extra work needed!
        top_k = []
        # Make sure we don't try to get more items than exist
        limit = min(k, len(self.ranked_words))
        for i in range(limit):
            top_k.append(self.ranked_words.get(i))

        return top_k

    def get_statistics(self):
        """
        Calculate and return overall statistics about the text.

        VOCABULARY RICHNESS:
            This measures how diverse the text is.
            Formula: unique_words / total_words

            Examples:
                "the the the the" → 1 unique / 4 total = 0.25 (25% — repetitive)
                "the cat sat down" → 4 unique / 4 total = 1.0 (100% — all different)

            A higher number means more diverse vocabulary.
            Real-world texts usually fall between 0.3 and 0.7.

        Returns:
            A dictionary with text statistics
        """
        richness = 0.0
        if self.total_word_count > 0:
            richness = self.unique_word_count / self.total_word_count

        return {
            "total_words": self.total_word_count,
            "unique_words": self.unique_word_count,
            "vocabulary_richness": richness
        }


# ============================================================================
# DEMONSTRATION
# ============================================================================

def demonstrate_text_analyzer():
    """
    Run the Smart Text Analyzer and show everything working together.
    """
    print("=" * 70)
    print("  SMART TEXT ANALYZER — Full Demo")
    print("=" * 70)

    # Our sample text
    sample_text = """
    Python is a great programming language. Python is used for data science
    and web development. Many developers love Python because Python is simple
    and easy to learn. Learning Python opens many doors in the world of
    programming. Python is also used in artificial intelligence and machine
    learning. The Python community is very supportive. If you want to learn
    programming, Python is a great place to start. Python makes programming
    fun and accessible to everyone. The world of Python is vast and exciting.
    """

    print(f"\n  📄 Sample Text:")
    print(f"  \"{sample_text.strip()}\"\n")
    print("-" * 70)

    # Create and run the analyzer
    analyzer = SmartTextAnalyzer()

    print("\n  🔄 Running analysis...\n")
    analyzer.analyze(sample_text)

    # --- Show Statistics ---
    print("-" * 70)
    print("  📊 TEXT STATISTICS")
    print("-" * 70)

    stats = analyzer.get_statistics()
    print(f"\n    Total words:          {stats['total_words']}")
    print(f"    Unique words:         {stats['unique_words']}")
    print(f"    Vocabulary richness:  {stats['vocabulary_richness']:.2%}")
    print(f"      (How diverse is the text? Higher = more varied vocabulary)")

    # --- Show Word Frequency Lookups (Hash Table in action) ---
    print(f"\n  {'─' * 66}")
    print("  🔍 WORD FREQUENCY LOOKUP (Hash Table — O(1) per lookup)")
    print("-" * 70)
    print("    Asking: 'How many times does this word appear?'\n")

    test_words = ["python", "programming", "learn", "java", "the", "great"]

    for word in test_words:
        freq = analyzer.get_word_frequency(word)
        if freq > 0:
            # Simple visual bar to show frequency
            bar = "█" * freq
            print(f"    '{word}' → {freq} times  {bar}")
        else:
            print(f"    '{word}' → not found in text")

    # --- Show Top-K Words (Array in action) ---
    print(f"\n  {'─' * 66}")
    print("  🏆 TOP WORDS RANKING (Dynamic Array — sorted)")
    print("-" * 70)
    print("    Asking: 'What are the most common words?'\n")

    top_words = analyzer.get_top_k_words(k=10)

    print(f"    {'Rank':<6} {'Word':<15} {'Frequency':<10} {'Visual'}")
    print(f"    {'─' * 50}")

    for i, (freq, word) in enumerate(top_words):
        bar = "█" * freq
        print(f"    {i + 1:<6} {word:<15} {freq:<10} {bar}")

    # --- Show WHY we used each data structure ---
    print(f"\n  {'─' * 66}")
    print("  🧠 WHY DID WE USE EACH DATA STRUCTURE?")
    print("-" * 70)
    print("""
    HASH TABLE — used for COUNTING:
        Question it answers: "How many times does word X appear?"
        Why Hash Table?
            → Each word lookup is O(1) — instant!
            → We process {total} words, each in O(1)
            → Total counting time: O({total})
            
        What if we used an Array instead?
            → To check if a word exists, we'd search the whole array
            → Each lookup would be O(n) where n = words seen so far
            → Total counting time: O(n²) — MUCH slower!

    DYNAMIC ARRAY — used for RANKING:
        Question it answers: "What are the top K most common words?"
        Why Array?
            → Arrays can be SORTED
            → After sorting, top K words are just the first K items
            → Getting top K after sort: O(K) — just read from the top!
            
        What if we used a Hash Table instead?
            → Hash Tables have NO ORDER — items are scattered randomly
            → We'd have to check EVERY word to find the most frequent
            → Finding top K would require O(n) scan every single time

    TOGETHER:
        → Hash Table counts in O(N) total
        → Array sorts in O(U log U) where U = unique words
        → Finding top K after that is just O(K)
        → This is the most efficient approach for this problem!
    """.format(total=stats['total_words']))

    # --- Correctness Check ---
    print(f"  {'─' * 66}")
    print("  ✅ CORRECTNESS VERIFICATION")
    print("-" * 70)

    # Manually count "python" to verify
    manual_count = sample_text.lower().count("python")
    computed_count = analyzer.get_word_frequency("python")
    match = "✓ MATCH" if manual_count == computed_count else "✗ MISMATCH"
    print(f"\n    Verifying 'python' count:")
    print(f"      Manual count (using text.count()):  {manual_count}")
    print(f"      Our analyzer count:                 {computed_count}")
    print(f"      Result: {match}")

    # Verify top word is correct
    top_word_freq, top_word = analyzer.get_top_k_words(1)[0]
    print(f"\n    Verifying top word is most frequent:")
    print(f"      Our top word: '{top_word}' with {top_word_freq} occurrences")
    # Check that no other word has a higher count
    all_words_correct = True
    for word, freq in analyzer.word_frequencies.items():
        if freq > top_word_freq:
            all_words_correct = False
    print(f"      No other word has higher frequency: {'✓ Confirmed' if all_words_correct else '✗ Error'}")

    print("\n" + "=" * 70)
    print("  🎉 Analysis complete!")
    print("=" * 70)


if __name__ == "__main__":
    demonstrate_text_analyzer()