class ExponentialFilter:
    """
    Exponential Moving Average (EMA) Filter.
    """
    def __init__(self, alpha=0.3, initial_val=0.0):
        self.alpha = alpha
        self.smoothed_val = initial_val

    def update(self, current_val):
        self.smoothed_val = self.alpha * current_val + (1.0 - self.alpha) * self.smoothed_val
        return self.smoothed_val

    def reset(self, val=0.0):
        self.smoothed_val = val


class CommandDebouncer:
    """
    Gesture Command Stability & Debounce Filter.
    """
    def __init__(self, required_consecutive=3, default_cmd='S'):
        self.required_consecutive = required_consecutive
        self.current_candidate = default_cmd
        self.candidate_count = 0
        self.confirmed_cmd = default_cmd

    def update(self, raw_cmd):
        if raw_cmd == self.current_candidate:
            self.candidate_count += 1
        else:
            self.current_candidate = raw_cmd
            self.candidate_count = 1

        if self.candidate_count >= self.required_consecutive:
            self.confirmed_cmd = self.current_candidate

        return self.confirmed_cmd
