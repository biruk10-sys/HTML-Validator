VOID_TAGS = ["br", "hr", "img", "meta", "link", "input"]

def is_name(name):
    if name == "" or not name[0].isalpha():
        return False
    for c in name:
        if not c.isalnum() and c != "-":
            return False
    return True

def find_tag_end(text, start):
    quote = ""
    for i in range(start + 1, len(text)):
        c = text[i]
        if quote != "":
            if c == quote:
                quote = ""
        elif c == '"' or c == "'":
            quote = c
        elif c == ">":
            return i
        elif c == "<":
            return -1
    return -1

def skip_spaces(s, i):
    while i < len(s) and s[i].isspace():
        i += 1
    return i

def check_attributes(s):
    i = 0
    while i < len(s):
        if not s[i].isspace():
            return False
        i = skip_spaces(s, i)
        if i == len(s):
            break
        start = i
        while i < len(s) and not s[i].isspace() and s[i] not in "=\"'/":
            i += 1
        if i == start:
            return False
        j = skip_spaces(s, i)
        if j < len(s) and s[j] == "=":
            j = skip_spaces(s, j + 1)
            # value must be in quotes
            if j == len(s) or s[j] not in "\"'":
                return False
            end = s.find(s[j], j + 1)
            if end == -1:
                return False
            i = end + 1
    return True

def tokenize(text):
    tokens = []
    i = 0
    line = 1
    while i < len(text):
        if text[i] != "<":
            end = text.find("<", i)
            if end == -1:
                end = len(text)
            part = text[i:end]
            if part.strip() != "":
                spaces = len(part) - len(part.lstrip())
                text_line = line + part[:spaces].count("\n")
                tokens.append(("text", part, text_line))
        elif text.startswith("<!--", i):
            end = text.find("-->", i + 4)
            if end == -1:
                tokens.append(("error", "Unfinished comment", line))
                break
            end += 3
        else:
            next_char = text[i + 1:i + 2]
            if not next_char.isalpha() and next_char != "/" and next_char != "!":
                tokens.append(("error", "Invalid '<' (use &lt; in text)", line))
                break
            close = find_tag_end(text, i)
            if close == -1:
                tokens.append(("error", "Unfinished tag", line))
                break
            inside = text[i + 1:close]
            end = close + 1
            if next_char == "!":
                words = inside.lower().split()
                if words != ["!doctype", "html"]:
                    tokens.append(("error", "Invalid doctype or comment", line))
                    break
                tokens.append(("doctype", "", line))
            elif next_char == "/":
                name = inside[1:].rstrip().lower()
                if not is_name(name):
                    tokens.append(("error", "Malformed closing tag", line))
                    break
                tokens.append(("close", name, line))
            else:
                self_closing = inside.endswith("/")
                if self_closing:
                    inside = inside[:-1]
                n = 0
                while n < len(inside) and (inside[n].isalnum() or inside[n] == "-"):
                    n += 1
                name = inside[:n].lower()
                if not check_attributes(inside[n:]):
                    tokens.append(("error", "Malformed tag <" + name + ">", line))
                    break
                if self_closing and name not in VOID_TAGS:
                    message = "<" + name + "> is not a void element, it cannot end with />"
                    tokens.append(("error", message, line))
                    break
                tokens.append(("open", name, line))
        line += text[i:end].count("\n")
        i = end
    return tokens