
def is_hit(positive, negative):
    if positive+negative >= 50 and positive/(positive+negative) >= 0.8:
        return True
    else:
        return False