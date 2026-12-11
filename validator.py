from stack import Stack
from tokenizer import VOID_TAGS

def validate(tokens):
    stack = Stack()
    has_doctype = False
    has_html = False
    has_head = False
    has_body = False
    for kind, value, line in tokens:
        error = "Line " + str(line) + ": "
        parent = ""
        if not stack.is_empty():
            parent = stack.peek()[0]
        if kind == "error":
            return error + value
        elif kind == "doctype":
            if has_doctype:
                return error + "Only one doctype is allowed"
            has_doctype = True
        elif kind == "text":
            if parent == "" or parent == "html" or parent == "head":
                return error + "Text is not allowed here"
        elif kind == "open":
            if parent == "":
                if value != "html" or has_html:
                    return error + "<" + value + "> is not allowed outside the single <html> root"
                if not has_doctype:
                    return error + "Missing <!DOCTYPE html> before <html>"
                has_html = True
            elif parent == "html":
                if value == "head" and not has_head:
                    has_head = True
                elif value == "body" and has_head and not has_body:
                    has_body = True
                else:
                    return error + "<html> must contain only <head> then <body>, found <" + value + ">"
            elif value == "html" or value == "head" or value == "body":
                return error + "<" + value + "> is in the wrong place"
            if value not in VOID_TAGS:
                stack.push((value, line))
        elif kind == "close":
            if value in VOID_TAGS:
                return error + "<" + value + "> is a void element and cannot have a closing tag"
            if parent == "":
                return error + "Found </" + value + "> but no tag is open"
            if parent != value:
                opened = str(stack.peek()[1])
                return error + "Expected </" + parent + ">, found </" + value + "> (<" + parent + "> opened on line " + opened + ")"
            if value == "html" and not has_body:
                return error + "<html> must have both <head> and <body>"
            stack.pop()
    if not stack.is_empty():
        name, line = stack.peek()
        return "Line " + str(line) + ": <" + name + "> was never closed"
    if not has_doctype:
        return "Line 1: Missing <!DOCTYPE html>"
    if not has_html:
        return "Line 1: Missing <html> element"
    return None