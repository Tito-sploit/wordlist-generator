# Wordlist Generator

An interactive Python command-line program that writes every possible string for one or more requested lengths, using a character set you provide. Repeated characters in the input character set are removed while keeping their original order. It uses only Python's standard library.

## Run

Use Python 3.6 or newer:

```sh
python3 wordlist_generator.py
```

Enter the character set, then enter each desired length on its own line. Enter `0` to finish the length list. At the output-file prompt, enter a filename or press Enter to use `wordlist.txt`.

## Example

Input:

```text
ab
2
0
example.txt
```

The program writes:

```text
aa
ab
ba
bb
```

## Size and intended use

For a character set with `k` unique characters, a requested length `L` produces `k^L` lines. The total grows very quickly as the character set or length grows. The program estimates output size and free disk space, and asks for confirmation when the total exceeds 50 million combinations. Use it only for authorised testing, such as testing password policies or systems you have permission to assess. Do not use generated lists against accounts or services without permission.
