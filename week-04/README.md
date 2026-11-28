### CSV vs JSON — Data Types

CSV stores all values as text, so numeric values must be converted using `int()` or `float()` before calculations.

JSON preserves data types such as integers, floats, strings, lists, and dictionaries, so `json.load()` automatically converts numeric values into Python numbers.