from break_manager import BreakManager


class FakeClock:
    def __init__(self, start=1_000_000.0):
        self.now = start

    def __call__(self):
        return self.now

    def advance_minutes(self, minutes):
        self.now += minutes * 60


def make_manager(interval=45):
    clock = FakeClock()
    return BreakManager(break_interval=interval, time_fn=clock), clock


class TestBreakTiming:
    def test_initial_state(self):
        manager, _ = make_manager()
        assert manager.get_time_working() == 0
        assert manager.get_time_since_break() == 0
        assert manager.breaks_taken == 0
        assert not manager.should_suggest_break()

    def test_suggests_break_after_interval(self):
        manager, clock = make_manager(interval=45)
        clock.advance_minutes(44)
        assert not manager.should_suggest_break()
        clock.advance_minutes(1)
        assert manager.should_suggest_break()

    def test_custom_interval(self):
        manager, clock = make_manager(interval=10)
        clock.advance_minutes(10)
        assert manager.should_suggest_break()

    def test_take_break_resets_timer(self):
        manager, clock = make_manager()
        clock.advance_minutes(50)
        manager.take_break()
        assert manager.breaks_taken == 1
        assert manager.get_time_since_break() == 0
        assert not manager.should_suggest_break()

    def test_time_working_keeps_accumulating(self):
        manager, clock = make_manager()
        clock.advance_minutes(50)
        manager.take_break()
        clock.advance_minutes(10)
        assert manager.get_time_working() == 60


class TestStatistics:
    def test_empty_statistics(self):
        manager, _ = make_manager()
        stats = manager.get_statistics()
        assert stats['total_breaks'] == 0
        assert stats['average_interval'] == 0

    def test_statistics_after_breaks(self):
        manager, clock = make_manager()
        clock.advance_minutes(40)
        manager.take_break()
        clock.advance_minutes(60)
        manager.take_break()
        stats = manager.get_statistics()
        assert stats['total_breaks'] == 2
        assert stats['shortest_session'] == 40.0
        assert stats['longest_session'] == 60.0
        assert stats['average_interval'] == 50.0

    def test_reset_clears_everything(self):
        manager, clock = make_manager()
        clock.advance_minutes(50)
        manager.take_break()
        manager.reset()
        assert manager.breaks_taken == 0
        assert manager.get_statistics()['total_breaks'] == 0
        assert manager.get_time_working() == 0


class TestFormattedTime:
    def test_minutes_format(self):
        manager, clock = make_manager()
        clock.advance_minutes(30)
        assert manager.get_formatted_time() == "30 min"

    def test_hours_format(self):
        manager, clock = make_manager()
        clock.advance_minutes(95)
        assert manager.get_formatted_time() == "1h 35m"
