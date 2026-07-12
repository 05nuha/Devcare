import time

from typing_analyzer import TypingAnalyzer


def make_analyzer_with_history(keys=0, backspaces=0, over_seconds=60):
    """Simulate a typing history ending now."""
    analyzer = TypingAnalyzer()
    now = time.time()
    analyzer.start_time = now - over_seconds
    interval = over_seconds / max(keys + backspaces, 1)
    t = analyzer.start_time
    for i in range(keys):
        t += interval
        analyzer.record_keystroke(is_backspace=False, timestamp=t)
    for i in range(backspaces):
        t += interval
        analyzer.record_keystroke(is_backspace=True, timestamp=t)
    return analyzer


class TestRecording:
    def test_counts_keystrokes_and_backspaces(self):
        analyzer = make_analyzer_with_history(keys=8, backspaces=2)
        assert analyzer.keystrokes == 10
        assert analyzer.backspaces == 2

    def test_backspace_ratio(self):
        analyzer = make_analyzer_with_history(keys=8, backspaces=2)
        assert analyzer.get_backspace_ratio() == 0.2

    def test_zero_keystrokes_ratio(self):
        assert TypingAnalyzer().get_backspace_ratio() == 0.0

    def test_old_keys_are_pruned_from_rolling_window(self):
        analyzer = TypingAnalyzer()
        now = time.time()
        analyzer.record_keystroke(timestamp=now - 120)  # outside the window
        analyzer.record_keystroke(timestamp=now)
        assert len(analyzer.keys_last_minute) == 1


class TestStressLevel:
    def test_low_with_no_data(self):
        assert TypingAnalyzer().get_stress_level() == "Low"

    def test_low_for_normal_typing(self):
        analyzer = make_analyzer_with_history(keys=100, backspaces=5)
        assert analyzer.get_stress_level() == "Low"

    def test_high_for_heavy_backspacing(self):
        analyzer = make_analyzer_with_history(keys=60, backspaces=40)
        assert analyzer.get_stress_level() == "High"

    def test_medium_for_moderate_backspacing(self):
        analyzer = make_analyzer_with_history(keys=80, backspaces=20)
        assert analyzer.get_stress_level() == "Medium"


class TestTypingSpeed:
    def test_speed_reflects_recent_keys(self):
        analyzer = make_analyzer_with_history(keys=120, backspaces=0, over_seconds=60)
        speed = analyzer.get_typing_speed()
        assert 100 <= speed <= 130

    def test_requires_minimum_data_window(self):
        analyzer = TypingAnalyzer()
        analyzer.start_time = time.time() - 2  # < 5s of data
        analyzer.record_keystroke()
        assert analyzer.get_typing_speed() == 0

    def test_reset(self):
        analyzer = make_analyzer_with_history(keys=10, backspaces=2)
        analyzer.reset()
        assert analyzer.keystrokes == 0
        assert analyzer.get_stress_level() == "Low"
