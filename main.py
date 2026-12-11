import sys
from tokenizer import tokenize
from validator import validate

def main():
    if len(sys.argv) != 2:
        print("Usage: python validator.py file.html")
        return
    path = sys.argv[1]
    if not path.lower().endswith(".html"):
        print("Error: please give a .html file")
        return
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print("Error: could not read the file:", e)
        return
    result = validate(tokenize(text))
    if result is None:
        print("Valid HTML under the assignment rules")
    else:
        print(result)

main()
