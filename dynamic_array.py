"""
============================================================================
ARRAY (DYNAMIC LIST) IMPLEMENTATION FROM SCRATCH
============================================================================

WHAT IS AN ARRAY?
-----------------
An array is the SIMPLEST and most FUNDAMENTAL data structure in programming.
Think of it like a row of numbered mailboxes:

    Index:  0       1       2       3       4
          ┌───┐   ┌───┐   ┌───┐   ┌───┐   ┌───┐
          │ A │   │ B │   │ C │   │ D │   │ E │
          └───┘   └───┘   └───┘   └───┘   └───┘

    - Each mailbox has a NUMBER (the index) — starts at 0
    - Each mailbox holds exactly ONE item (the value)
    - The mailboxes are RIGHT NEXT TO each other (contiguous memory)
    - You can go directly to any mailbox by its number — no searching!

This is why arrays are so powerful:
    - Access any item by index: O(1) — just jump directly to it
    - Very memory efficient — items stored right next to each other
    - Cache-friendly — computers love reading sequential memory

STATIC vs DYNAMIC ARRAYS
-------------------------
STATIC Array (like in C/Java):
    - Fixed size — you decide the size when you create it
    - Can't grow or shrink
    - Very fast, very memory efficient
    - But what if you need more space? You're stuck!

DYNAMIC Array (like Python's list):
    - Starts with some capacity (number of slots)
    - Can GROW when you add more items than it can hold
    - How does it grow?
        1. Create a NEW, bigger array (usually double the size)
        2. COPY all old items into the new array
        3. Add the new item
        4. Throw away the old array
    - This copying is expensive (O(n)), but it happens RARELY
    - Over many insertions, the average cost is still O(1)
      (This is called AMORTIZED analysis — same concept as hash table resizing!)

WE ARE BUILDING A DYNAMIC ARRAY FROM SCRATCH.
This means we manage our own storage and handle growing manually.

HOW PYTHON LISTS ACTUALLY WORK (under the hood):
------------------------------------------------
Python's built-in list IS a dynamic array. But we're building our own
to understand exactly what's happening inside. This is like learning
to cook a dish before ordering it at a restaurant — you understand 
every ingredient and step.

COMPARISON WITH HASH TABLE:
---------------------------
    Hash Table:
    ✓ O(1) lookup by key ("give me the count for 'python'")
    ✗ NO natural ordering — items aren't sorted
    ✗ Finding top-K items requires extra work

    Array:
    ✗ O(n) lookup by value ("find where 'python' is stored")
    ✓ CAN be sorted — items arranged in order
    ✓ Finding top-K is easy once sorted — just take first K items
    ✓ Simple to iterate through in order

    TOGETHER they are powerful:
    → Use Hash Table to COUNT frequencies (fast lookup)
    → Use Array to SORT and RANK (ordered access)
    → This is exactly what our Text Analyzer will do!

TIME COMPLEXITY SUMMARY:
------------------------
    Access by index:    O(1)  — jump directly to position
    Append (end):       O(1)  amortized — add to end, resize if needed
    Insert (middle):    O(n)  — must shift all items after the position
    Delete (middle):    O(n)  — must shift all items after the position
    Search (by value):  O(n)  — must check each item one by one
    Sort:               O(n log n) — using an efficient sorting algorithm

SPACE COMPLEXITY:
-----------------
    O(n) for n items stored
    Note: Actual allocated space might be larger due to dynamic resizing
    (e.g., 10 items might occupy an array with capacity 16)
============================================================================
"""


class DynamicArray:
    """
    A dynamic array (like Python's list) built from scratch.
    
    We use Python's list ONLY as the underlying raw storage container.
    All the logic (resizing, inserting, searching, sorting) is implemented
    by us — we don't use any built-in list methods except basic indexing.
    
    Internal Structure:
        self._data     → The actual storage (a Python list of fixed slots)
        self._size     → How many items are ACTUALLY stored (might be less than capacity)
        self._capacity → How many slots are available (total size of _data)
    
    Example state after inserting "apple", "banana", "cherry":
        _data:     ["apple", "banana", "cherry", None, None, None, None, None]
        _size:     3        (3 items stored)
        _capacity: 8        (8 total slots)
    
    The None values are EMPTY slots — we allocated space but haven't used it yet.
    """

    def __init__(self, initial_capacity=8):
        """
        Create a new dynamic array.

        Args:
            initial_capacity: How many slots to start with.
                              We use 8 as default — small enough to see
                              resizing happen, but big enough for small demos.

        What happens here:
            1. We set the capacity (total slots available)
            2. We set size to 0 (no items stored yet)
            3. We create the internal storage — a list filled with None values
               None is a placeholder meaning "this slot is empty"

        Example:
            After __init__ with capacity=4:
            _data:     [None, None, None, None]
            _size:     0
            _capacity: 4
        """
        self._capacity = initial_capacity
        self._size = 0
        # Create storage with 'initial_capacity' empty slots
        # [None] * 4 creates [None, None, None, None]
        self._data = [None] * self._capacity

    def _resize(self, new_capacity):
        """
        Grow (or shrink) the internal storage to a new capacity.

        WHY do we need this?
            Our array has a fixed number of slots. When it's full and we
            want to add more items, we need a bigger array.

        WHAT happens step by step:
            1. Create a brand new array with the new capacity
            2. Copy all existing items from old array to new array
               (We only copy _size items — the rest are empty None slots)
            3. Replace the old array with the new one
            4. Update the capacity

        Example:
            Before resize (capacity=4, size=4):
                _data = ["apple", "banana", "cherry", "date"]

            After resize to capacity=8:
                _data = ["apple", "banana", "cherry", "date", None, None, None, None]

        Args:
            new_capacity: The new number of slots

        Time Complexity: O(n) — we copy every item once
        This is expensive, but happens rarely (only when full).
        """
        # Step 1: Create new empty array with the new capacity
        new_data = [None] * new_capacity

        # Step 2: Copy all existing items to the new array
        # We only copy up to _size (the actual items, not the empty Nones)
        for i in range(self._size):
            new_data[i] = self._data[i]

        # Step 3: Replace old array with new one
        # The old array will be garbage collected (Python frees the memory)
        self._data = new_data

        # Step 4: Update the capacity
        self._capacity = new_capacity

    def append(self, value):
        """
        Add an item to the END of the array.

        This is the most common operation — adding items one by one.

        Step by step:
            1. Check if the array is FULL (size == capacity)
               - If full → resize to double the capacity
            2. Place the new item at position [size] (the first empty slot)
            3. Increment size by 1

        Why add at the END?
            - It's O(1) — no items need to be moved
            - If we added at the beginning, we'd shift ALL items → O(n)!

        Example:
            Before: _data = ["apple", "banana", None, None], size=2
            append("cherry")
            After:  _data = ["apple", "banana", "cherry", None], size=3

        Args:
            value: The item to add

        Time Complexity:
            O(1) amortized — usually just places the item
            O(n) occasionally — when resize is needed
        """
        # Step 1: If array is full, double its capacity
        if self._size == self._capacity:
            self._resize(self._capacity * 2)  # Double the capacity

        # Step 2: Place the item at the next empty slot
        # self._size always points to the first empty position
        self._data[self._size] = value

        # Step 3: One more item is now stored
        self._size += 1

    def get(self, index):
        """
        Retrieve the item at a specific index (position).

        This is the SUPERPOWER of arrays — direct access in O(1)!
        No searching needed. You just jump directly to the position.

        How it works:
            1. Check if the index is valid (within bounds)
            2. Return the item at that index

        Args:
            index: The position to look at (0-based)
                   Negative indices count from the end:
                   -1 = last item, -2 = second to last, etc.

        Returns:
            The item at the given index

        Raises:
            IndexError: If the index is out of bounds

        Example:
            _data = ["apple", "banana", "cherry"], size=3
            get(0)  → "apple"
            get(2)  → "cherry"
            get(-1) → "cherry" (last item)
            get(5)  → IndexError! (no item at position 5)

        Time Complexity: O(1) — just one direct access
        """
        # Handle negative indices (convert to positive)
        # Example: index=-1, size=3 → actual index = 3 + (-1) = 2 (last item)
        if index < 0:
            index = self._size + index

        # Check if index is valid
        if index < 0 or index >= self._size:
            raise IndexError(
                f"Index {index} is out of bounds. "
                f"Valid range: 0 to {self._size - 1}"
            )

        # Direct access — this is O(1)!
        return self._data[index]

    def set(self, index, value):
        """
        Replace the item at a specific index with a new value.

        Similar to get() but instead of reading, we write.

        Args:
            index: The position to update
            value: The new value to store there

        Raises:
            IndexError: If the index is out of bounds

        Example:
            _data = ["apple", "banana", "cherry"], size=3
            set(1, "blueberry")
            _data = ["apple", "blueberry", "cherry"], size=3

        Time Complexity: O(1) — just one direct write
        """
        # Handle negative indices
        if index < 0:
            index = self._size + index

        # Check bounds
        if index < 0 or index >= self._size:
            raise IndexError(
                f"Index {index} is out of bounds. "
                f"Valid range: 0 to {self._size - 1}"
            )

        # Direct write — O(1)
        self._data[index] = value

    def insert_at(self, index, value):
        """
        Insert an item at a specific position, shifting everything after it.

        This is more expensive than append() because we need to MOVE items.

        Step by step:
            1. Check if we need to resize (if full)
            2. Shift all items from 'index' onward one position to the RIGHT
               (We go from the end backwards to avoid overwriting)
            3. Place the new item at 'index'
            4. Increment size

        Example:
            Before: ["apple", "cherry", "date", None], size=3
            insert_at(1, "banana")
            
            Shifting:
                Position 3 ← Position 2: ["apple", "cherry", "date", "date"]
                Position 2 ← Position 1: ["apple", "cherry", "cherry", "date"]
            Place new item:
                Position 1 = "banana":   ["apple", "banana", "cherry", "date"]
            After:  ["apple", "banana", "cherry", "date"], size=4

        Args:
            index: Where to insert (0 = beginning, size = end)
            value: The item to insert

        Time Complexity: O(n) — shifting items takes linear time
        """
        # Handle negative indices
        if index < 0:
            index = self._size + index

        # Clamp index to valid range [0, size]
        if index < 0:
            index = 0
        if index > self._size:
            index = self._size

        # Resize if full
        if self._size == self._capacity:
            self._resize(self._capacity * 2)

        # Shift items to the right, starting from the end
        # We go BACKWARDS to avoid overwriting items we haven't moved yet
        i = self._size  # Start at the first empty slot
        while i > index:
            self._data[i] = self._data[i - 1]  # Copy item one position right
            i -= 1

        # Place the new item
        self._data[index] = value
        self._size += 1

    def delete_at(self, index):
        """
        Remove the item at a specific index, shifting everything after it LEFT.

        This is the opposite of insert_at — we shift items left to fill the gap.

        Step by step:
            1. Save the item we're about to delete (to return it)
            2. Shift all items after 'index' one position to the LEFT
               (This overwrites the deleted item and closes the gap)
            3. Set the last occupied slot to None (clear it)
            4. Decrement size

        Example:
            Before: ["apple", "banana", "cherry", "date"], size=4
            delete_at(1)  → removes "banana"

            Shifting:
                Position 1 ← Position 2: ["apple", "cherry", "cherry", "date"]
                Position 2 ← Position 3: ["apple", "cherry", "date", "date"]
            Clear last:
                Position 3 = None:       ["apple", "cherry", "date", None]
            After: ["apple", "cherry", "date", None], size=3
            Returns: "banana"

        Args:
            index: The position to remove

        Returns:
            The item that was removed

        Raises:
            IndexError: If index is out of bounds

        Time Complexity: O(n) — shifting items takes linear time
        """
        # Handle negative indices
        if index < 0:
            index = self._size + index

        # Check bounds
        if index < 0 or index >= self._size:
            raise IndexError(
                f"Index {index} is out of bounds. "
                f"Valid range: 0 to {self._size - 1}"
            )

        # Save the item we're removing
        removed_item = self._data[index]

        # Shift items left to fill the gap
        i = index
        while i < self._size - 1:
            self._data[i] = self._data[i + 1]  # Copy item one position left
            i += 1

        # Clear the last slot (it's now a duplicate after shifting)
        self._data[self._size - 1] = None
        self._size -= 1

        return removed_item

    def search(self, value):
        """
        Find the INDEX of a value in the array.

        This is where arrays are slower than hash tables — we have to check
        each item ONE BY ONE until we find it (or reach the end).

        This is called LINEAR SEARCH — O(n) in the worst case.

        Args:
            value: The item to search for

        Returns:
            The index of the first occurrence, or -1 if not found
            (Returning -1 for "not found" is a common convention)

        Example:
            _data = ["apple", "banana", "cherry"], size=3
            search("banana") → 1
            search("grape")  → -1 (not found)

        Time Complexity:
            Best case:    O(1) — item is at the very beginning
            Average case: O(n/2) = O(n) — item is somewhere in the middle
            Worst case:   O(n) — item is at the end or not present
        """
        # Check each item one by one
        for i in range(self._size):
            if self._data[i] == value:
                return i  # Found it! Return the index

        # If we checked everything and didn't find it
        return -1

    def sort(self, reverse=False):
        """
        Sort the items in the array IN PLACE.

        We implement a simple and clean sorting algorithm here.
        We use INSERTION SORT for clarity, but note the complexity trade-offs
        at the bottom.

        HOW INSERTION SORT WORKS:
        Think of sorting a hand of playing cards:
            1. Pick up the second card
            2. Compare it with the first — put it in the right position
            3. Pick up the third card
            4. Slide it into the correct position among the already-sorted cards
            5. Repeat until all cards are sorted

        Example:
            Start:    [5, 2, 8, 1, 9]
            Step 1:   [2, 5, 8, 1, 9]  ← 2 moved before 5
            Step 2:   [2, 5, 8, 1, 9]  ← 8 already in right place
            Step 3:   [1, 2, 5, 8, 9]  ← 1 moved to the very front
            Step 4:   [1, 2, 5, 8, 9]  ← 9 already in right place
            Done!

        Args:
            reverse: If True, sort in descending order (largest first)
                     If False (default), sort in ascending order (smallest first)

        Time Complexity:
            Best case:    O(n)     — already sorted
            Average case: O(n²)    — random order
            Worst case:   O(n²)    — reverse sorted
            
            NOTE: For large arrays, algorithms like Merge Sort O(n log n)
            or Python's built-in Timsort O(n log n) are better.
            We use Insertion Sort here because it's easy to understand
            and see what's happening step by step.

        Space Complexity: O(1) — sorts in place, no extra array needed
        """
        # Go through each item starting from the second one (index 1)
        # The first item is trivially "sorted" by itself
        for i in range(1, self._size):
            # This is the item we're going to INSERT into the correct position
            current_item = self._data[i]

            # j starts just before i — we'll move backwards through sorted portion
            j = i - 1

            # Shift items that are BIGGER than current_item one position right
            # This makes room for current_item in its correct position
            # The comparison flips if we want reverse (descending) order
            if reverse:
                while j >= 0 and self._data[j] < current_item:
                    self._data[j + 1] = self._data[j]  # Shift right
                    j -= 1
            else:
                while j >= 0 and self._data[j] > current_item:
                    self._data[j + 1] = self._data[j]  # Shift right
                    j -= 1

            # Place current_item in its correct sorted position
            self._data[j + 1] = current_item

    def get_all(self):
        """
        Return a NEW list containing all stored items.

        We create a COPY — not a reference to our internal data.
        This is important! If we returned self._data directly,
        someone could modify our internal state from outside.
        This is called DEFENSIVE COPYING — a key software engineering practice.

        Returns:
            A new list with all items (no None placeholders)

        Time Complexity: O(n) — copies n items
        """
        # Create a new list with only the actual items (not the None slots)
        result = [None] * self._size
        for i in range(self._size):
            result[i] = self._data[i]
        return result

    def __len__(self):
        """Allow using len() on our array. Returns number of stored items."""
        return self._size

    def __str__(self):
        """Readable string for printing. Shows only actual items, not empty slots."""
        items = self.get_all()
        return f"DynamicArray(size={self._size}, capacity={self._capacity}, data={items})"


# ============================================================================
# DEMONSTRATION
# ============================================================================

def demonstrate_dynamic_array():
    """
    Show the dynamic array working step by step.
    """
    print("=" * 70)
    print("  DYNAMIC ARRAY DEMONSTRATION")
    print("=" * 70)

    # --- PART 1: Basic Operations ---
    print("\n📌 PART 1: Basic Operations")
    print("-" * 70)

    arr = DynamicArray(initial_capacity=4)  # Small capacity to see resizing
    print(f"\n  Created array: capacity={arr._capacity}, size={arr._size}")
    print(f"  Internal storage: {arr._data}")

    # Append items
    print("\n  Appending items one by one...")
    fruits = ["apple", "banana", "cherry", "date", "elderberry", "fig"]

    for fruit in fruits:
        old_capacity = arr._capacity
        arr.append(fruit)
        new_capacity = arr._capacity

        if new_capacity != old_capacity:
            print(f"    → Appended '{fruit}' → ⚡ RESIZE! Capacity: {old_capacity} → {new_capacity}")
        else:
            print(f"    → Appended '{fruit}' → size={arr._size}, capacity={arr._capacity}")
        print(f"      Storage: {arr._data}")

    # Access by index
    print("\n  Accessing items by index...")
    print(f"    → Index 0:  {arr.get(0)}")
    print(f"    → Index 2:  {arr.get(2)}")
    print(f"    → Index -1: {arr.get(-1)} (last item)")

    # Update an item
    print("\n  Updating index 1 from 'banana' to 'blueberry'...")
    arr.set(1, "blueberry")
    print(f"    → Array now: {arr.get_all()}")

    # Insert in the middle
    print("\n  Inserting 'coconut' at index 2...")
    arr.insert_at(2, "coconut")
    print(f"    → Array now: {arr.get_all()}")

    # Delete from the middle
    print("\n  Deleting item at index 3...")
    removed = arr.delete_at(3)
    print(f"    → Removed: '{removed}'")
    print(f"    → Array now: {arr.get_all()}")

    # Search
    print("\n  Searching for items...")
    search_terms = ["cherry", "grape", "fig"]
    for term in search_terms:
        index = arr.search(term)
        if index != -1:
            print(f"    → '{term}' found at index {index}")
        else:
            print(f"    → '{term}' not found (-1)")

    # --- PART 2: Sorting ---
    print("\n\n📌 PART 2: Sorting")
    print("-" * 70)

    # Create array of numbers to sort
    num_arr = DynamicArray()
    numbers = [5, 2, 8, 1, 9, 3, 7, 4, 6]

    print(f"\n  Adding numbers: {numbers}")
    for num in numbers:
        num_arr.append(num)
    print(f"  Before sort: {num_arr.get_all()}")

    # Sort ascending
    num_arr.sort(reverse=False)
    print(f"  After sort (ascending):  {num_arr.get_all()}")

    # Sort descending
    num_arr.sort(reverse=True)
    print(f"  After sort (descending): {num_arr.get_all()}")

    # --- PART 3: Sorting Word-Frequency Tuples ---
    print("\n\n📌 PART 3: Sorting Word-Frequency Pairs (Real Use Case)")
    print("-" * 70)
    print("  This is how we'll use the array in our Text Analyzer!")
    print("  We store (frequency, word) tuples so sorting by frequency")
    print("  automatically ranks words from most to least common.\n")

    # Simulate word frequencies (as if they came from a Hash Table)
    word_freq_pairs = [
        (5, "python"),
        (12, "the"),
        (3, "code"),
        (8, "data"),
        (1, "rust"),
        (7, "learn"),
        (15, "is"),
    ]

    # Store in our dynamic array
    freq_arr = DynamicArray()
    for pair in word_freq_pairs:
        freq_arr.append(pair)

    print(f"  Before sorting:")
    print(f"  {'Word':<12} {'Frequency'}")
    print(f"  {'-' * 22}")
    for i in range(len(freq_arr)):
        freq, word = freq_arr.get(i)
        print(f"  {word:<12} {freq}")

    # Sort descending — tuples compare by first element (frequency) first!
    # So (15, "is") > (12, "the") > (8, "data") etc.
    freq_arr.sort(reverse=True)

    print(f"\n  After sorting (by frequency, highest first):")
    print(f"  {'Rank':<6} {'Word':<12} {'Frequency'}")
    print(f"  {'-' * 30}")
    for i in range(len(freq_arr)):
        freq, word = freq_arr.get(i)
        print(f"  {i + 1:<6} {word:<12} {freq}")

    # Getting Top-K is now trivial!
    print(f"\n  🏆 Top 3 words (just take first 3 after sorting!):")
    for i in range(3):
        freq, word = freq_arr.get(i)
        print(f"     {i + 1}. '{word}' — {freq} times")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    demonstrate_dynamic_array()