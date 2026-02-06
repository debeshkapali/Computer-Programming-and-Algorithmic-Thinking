"""
Hash Table Implementation from Scratch
========================================

A hash table (hash map) is a data structure that implements an associative array,
mapping keys to values. It uses a hash function to compute an index into an array
of buckets or slots, from which the desired value can be found.

Key Concepts:
- Hash Function: Converts keys into array indices
- Collision Handling: What to do when two keys hash to the same index
- Load Factor: Ratio of stored elements to table capacity
- Dynamic Resizing: Growing the table when it gets too full

Time Complexity Goals:
- Average case: O(1) for insert, delete, and lookup
- Worst case: O(n) when all keys collide (rare with good hash function)

Space Complexity: O(n) where n is the number of key-value pairs
"""

class HashTable:
    """
    A hash table implementation using separate chaining for collision resolution.
    
    Separate chaining means each bucket contains a linked list (we'll use Python lists)
    of key-value pairs that hash to the same index.
    
    Why separate chaining?
    - Simple to implement and understand
    - Performance degrades gracefully under high load
    - No clustering issues like open addressing
    - Easy to delete elements
    """
    
    def __init__(self, initial_capacity=16, load_factor_threshold=0.75):
        """
        Initialize the hash table.
        
        Args:
            initial_capacity: Starting size of the internal array
            load_factor_threshold: When to resize (0.75 means resize at 75% full)
        
        Design decisions:
        - Start with capacity=16: Power of 2 is common (helps with bitwise operations)
        - Load factor=0.75: Industry standard balancing space vs performance
        """
        self.capacity = initial_capacity
        self.load_factor_threshold = load_factor_threshold
        self.size = 0  # Number of key-value pairs currently stored
        
        # Create array of empty buckets (each bucket is a list for chaining)
        self.buckets = [[] for _ in range(self.capacity)]
    
    def _hash(self, key):
        """
        Hash function: Converts a key to an array index.
        
        Args:
            key: The key to hash (must be hashable - strings, numbers, tuples)
        
        Returns:
            An index in the range [0, capacity-1]
        
        Implementation:
        - Use Python's built-in hash() for the key
        - Modulo by capacity to fit within array bounds
        
        Why this approach?
        - Python's hash() is well-tested and handles different types
        - Modulo ensures index is always valid
        - Simple and reliable
        
        Time Complexity: O(1)
        """
        return hash(key) % self.capacity
    
    def _resize(self):
        """
        Resize the hash table when load factor exceeds threshold.
        
        This is called automatically when the table gets too full.
        
        Process:
        1. Double the capacity
        2. Create new bucket array
        3. Rehash all existing key-value pairs into new buckets
        
        Why resize?
        - Keeps average chain length short
        - Maintains O(1) average performance
        - Prevents performance degradation as table fills
        
        Time Complexity: O(n) where n is current number of elements
        Space Complexity: O(n) for the new array
        """
        old_buckets = self.buckets
        self.capacity *= 2  # Double the capacity
        self.buckets = [[] for _ in range(self.capacity)]
        self.size = 0  # Will be recounted as we reinsert
        
        # Rehash all existing key-value pairs
        for bucket in old_buckets:
            for key, value in bucket:
                self.insert(key, value)  # Reinsert using new capacity
    
    def insert(self, key, value):
        """
        Insert or update a key-value pair.
        
        Args:
            key: The key to insert/update
            value: The value to associate with the key
        
        Process:
        1. Hash the key to find the bucket
        2. Search the bucket for existing key
        3. Update if found, append if new
        4. Check if resize is needed
        
        Time Complexity:
        - Average case: O(1)
        - Worst case: O(n) if all keys hash to same bucket
        
        Space Complexity: O(1) unless resize occurs, then O(n)
        """
        # Check if we need to resize before inserting
        if self.size / self.capacity >= self.load_factor_threshold:
            self._resize()
        
        index = self._hash(key)
        bucket = self.buckets[index]
        
        # Check if key already exists in this bucket
        for i, (k, v) in enumerate(bucket):
            if k == key:
                # Update existing key
                bucket[i] = (key, value)
                return
        
        # Key doesn't exist, add new pair
        bucket.append((key, value))
        self.size += 1
    
    def get(self, key, default=None):
        """
        Retrieve the value associated with a key.
        
        Args:
            key: The key to look up
            default: Value to return if key not found
        
        Returns:
            The value associated with key, or default if not found
        
        Time Complexity:
        - Average case: O(1)
        - Worst case: O(n) if all keys in same bucket
        """
        index = self._hash(key)
        bucket = self.buckets[index]
        
        # Linear search through the bucket
        for k, v in bucket:
            if k == key:
                return v
        
        return default
    
    def delete(self, key):
        """
        Remove a key-value pair from the hash table.
        
        Args:
            key: The key to remove
        
        Returns:
            True if key was found and removed, False otherwise
        
        Time Complexity:
        - Average case: O(1)
        - Worst case: O(n) if all keys in same bucket
        """
        index = self._hash(key)
        bucket = self.buckets[index]
        
        # Search for the key in the bucket
        for i, (k, v) in enumerate(bucket):
            if k == key:
                bucket.pop(i)  # Remove the pair
                self.size -= 1
                return True
        
        return False
    
    def contains(self, key):
        """
        Check if a key exists in the hash table.
        
        Time Complexity: Same as get() - O(1) average, O(n) worst
        """
        return self.get(key) is not None
    
    def get_load_factor(self):
        """
        Calculate current load factor (size/capacity).
        
        This helps understand how full the table is.
        Lower load factor = fewer collisions but more wasted space
        Higher load factor = more collisions but better space efficiency
        """
        return self.size / self.capacity if self.capacity > 0 else 0
    
    def __len__(self):
        """Return the number of key-value pairs."""
        return self.size
    
    def __str__(self):
        """String representation for debugging."""
        items = []
        for bucket in self.buckets:
            items.extend(bucket)
        return f"HashTable({dict(items)})"


# ============================================================================
# DEMONSTRATION: Hash Table in Action with Text Processing
# ============================================================================

def demonstrate_hash_table():
    """
    Show the hash table working with real text data.
    This demonstrates word frequency counting - a classic use case.
    """
    print("=" * 70)
    print("HASH TABLE DEMONSTRATION: Word Frequency Counter")
    print("=" * 70)
    
    # Sample text to analyze
    text = """
    The quick brown fox jumps over the lazy dog. The dog was not amused.
    The fox was quick and the dog was lazy. Quick thinking saved the day.
    """
    
    # Create hash table
    word_freq = HashTable()
    
    # Process text: convert to lowercase, remove punctuation, split into words
    words = text.lower().replace('.', '').replace(',', '').split()
    
    print(f"\nProcessing {len(words)} words...\n")
    
    # Count word frequencies
    for word in words:
        current_count = word_freq.get(word, 0)
        word_freq.insert(word, current_count + 1)
    
    # Display results
    print(f"Unique words found: {len(word_freq)}")
    print(f"Load factor: {word_freq.get_load_factor():.2f}")
    print(f"Capacity: {word_freq.capacity}")
    print(f"\nWord frequencies:")
    print("-" * 40)
    
    # Get all words and their counts
    all_words = []
    for bucket in word_freq.buckets:
        all_words.extend(bucket)
    
    # Sort by frequency (highest first)
    all_words.sort(key=lambda x: x[1], reverse=True)
    
    for word, count in all_words[:10]:  # Show top 10
        print(f"{word:15} : {count:3} times")
    
    print("\n" + "=" * 70)
    print("COMPLEXITY ANALYSIS")
    print("=" * 70)
    print("""
    Operations performed:
    - Inserted ~30 key-value pairs
    - Each insertion: O(1) average time
    - Total time: O(n) where n = number of words
    
    Alternative approaches:
    1. Sorted Array: O(n log n) to build, O(log n) to search
    2. Unsorted Array: O(n) to build, O(n) to search
    3. Hash Table: O(n) to build, O(1) to search ✓ WINNER
    
    Memory usage:
    - Hash table: O(unique_words) space
    - Actual capacity used: {} buckets for {} items
    - Efficiency: {:.1f}% of buckets used
    """.format(
        word_freq.capacity,
        len(word_freq),
        (len(word_freq) / word_freq.capacity) * 100
    ))


if __name__ == "__main__":
    demonstrate_hash_table()