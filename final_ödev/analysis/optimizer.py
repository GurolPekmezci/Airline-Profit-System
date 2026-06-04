def choose_best(options):
    return max(options, key=lambda x: x["profit"])