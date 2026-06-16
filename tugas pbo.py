"""
tests/test_todo_app.py
Test suite komprehensif untuk aplikasi Todo List OOP.

Mencakup:
    - Unit test per modul (>30 test)
    - Integration test end-to-end (5 skenario)
    - Coverage target >= 80%

Jalankan dengan:
    pytest tests/test_todo_app.py -v
    pytest tests/test_todo_app.py --cov=src --cov-report=term-missing
"""

import json
import os
import tempfile
from datetime import date, timedelta

import pytest

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src import (
    Category, DaftarKategori, DaftarTask, Priority, TaskStatus,
    TodoManager, Task, RecurringTask, SubTask,
    ConsoleNotifier, EmailNotifier, LogFileNotifier, NotificationManager,
    TextReportStrategy, CSVReportStrategy, SummaryReportStrategy, ReportGenerator,
)
from src.exceptions import (
    TaskNotFoundError, TaskValidationError, DuplicateTaskError,
    CategoryNotFoundError, InvalidTransitionError,
)


# ══════════════════════════════════════════════════════════════════════════════
# FIXTURES
# ══════════════════════════════════════════════════════════════════════════════

@pytest.fixture
def simple_task():
    return Task("Belajar Python", "Kuliah", Priority.HIGH)

@pytest.fixture
def task_with_deadline():
    return Task(
        "Submit Laporan", "Kuliah", Priority.URGENT,
        deadline=date.today() + timedelta(days=3)
    )

@pytest.fixture
def overdue_task():
    return Task(
        "Tugas Terlambat", "Kuliah", Priority.HIGH,
        deadline=date.today() - timedelta(days=2)
    )

@pytest.fixture
def manager():
    nm = NotificationManager([])   # no console noise during tests
    return TodoManager("Test Workspace", notifier=nm)

@pytest.fixture
def manager_with_tasks(manager):
    t1 = manager.buat_task("Task A", "Kuliah", Priority.HIGH)
    t2 = manager.buat_task("Task B", "Kerja", Priority.MEDIUM)
    t3 = manager.buat_task("Task C", "Kuliah", Priority.LOW,
                           deadline=date.today() + timedelta(days=5))
    return manager, t1, t2, t3


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 1: EXCEPTIONS
# ══════════════════════════════════════════════════════════════════════════════

class TestExceptions:
    def test_task_not_found_error(self):
        err = TaskNotFoundError("abc-123")
        assert "abc-123" in str(err)
        assert err.task_id == "abc-123"

    def test_task_validation_error(self):
        err = TaskValidationError("title", "tidak boleh kosong")
        assert "title" in str(err)
        assert err.field == "title"

    def test_duplicate_task_error(self):
        err = DuplicateTaskError("Belajar")
        assert "Belajar" in str(err)

    def test_category_not_found_error(self):
        err = CategoryNotFoundError("Hobi")
        assert "Hobi" in str(err)
        assert err.category_name == "Hobi"

    def test_invalid_transition_error(self):
        err = InvalidTransitionError("PENDING", "DONE", "Tidak bisa langsung")
        assert "PENDING" in str(err)
        assert "DONE" in str(err)
        assert err.from_state == "PENDING"
        assert err.to_state == "DONE"


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 2: ENUMS
# ══════════════════════════════════════════════════════════════════════════════

class TestEnums:
    def test_priority_labels(self):
        assert Priority.LOW.label == "Rendah"
        assert Priority.MEDIUM.label == "Sedang"
        assert Priority.HIGH.label == "Tinggi"
        assert Priority.URGENT.label == "Mendesak"

    def test_priority_ordering(self):
        assert Priority.LOW < Priority.HIGH
        assert Priority.URGENT > Priority.MEDIUM

    def test_priority_emojis(self):
        assert Priority.LOW.emoji == "🟢"
        assert Priority.URGENT.emoji == "🔴"

    def test_task_status_terminal(self):
        assert TaskStatus.DONE.is_terminal is True
        assert TaskStatus.CANCELLED.is_terminal is True
        assert TaskStatus.PENDING.is_terminal is False
        assert TaskStatus.IN_PROGRESS.is_terminal is False

    def test_task_status_labels(self):
        assert TaskStatus.PENDING.label == "Menunggu"
        assert TaskStatus.DONE.label == "Selesai"


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 3: TASK
# ══════════════════════════════════════════════════════════════════════════════

class TestTask:
    def test_task_creation(self, simple_task):
        assert simple_task.title == "Belajar Python"
        assert simple_task.category == "Kuliah"
        assert simple_task.priority == Priority.HIGH
        assert simple_task.status == TaskStatus.PENDING

    def test_task_id_generated(self, simple_task):
        assert len(simple_task.task_id) == 36   # UUID4 format

    def test_task_title_validation_empty(self):
        with pytest.raises(TaskValidationError) as exc:
            Task("", "Kuliah")
        assert exc.value.field == "title"

    def test_task_title_validation_too_long(self):
        with pytest.raises(TaskValidationError):
            Task("x" * 201, "Kuliah")

    def test_task_invalid_priority(self, simple_task):
        with pytest.raises(TaskValidationError):
            simple_task.priority = "HIGH"   # bukan enum

    def test_task_state_machine_valid_transition(self, simple_task):
        simple_task.start()
        assert simple_task.status == TaskStatus.IN_PROGRESS
        simple_task.complete()
        assert simple_task.status == TaskStatus.DONE

    def test_task_state_machine_invalid_transition(self, simple_task):
        with pytest.raises(InvalidTransitionError):
            simple_task.complete()   # PENDING tidak bisa langsung DONE

    def test_task_cancel_from_pending(self, simple_task):
        simple_task.cancel()
        assert simple_task.status == TaskStatus.CANCELLED

    def test_task_cancel_from_in_progress(self, simple_task):
        simple_task.start()
        simple_task.cancel()
        assert simple_task.status == TaskStatus.CANCELLED

    def test_task_terminal_state_cannot_transition(self, simple_task):
        simple_task.start()
        simple_task.complete()
        with pytest.raises(InvalidTransitionError):
            simple_task.cancel()

    def test_task_pause(self, simple_task):
        simple_task.start()
        simple_task.pause()
        assert simple_task.status == TaskStatus.PENDING

    def test_task_is_overdue_true(self, overdue_task):
        assert overdue_task.is_overdue is True

    def test_task_is_overdue_false_no_deadline(self, simple_task):
        assert simple_task.is_overdue is False

    def test_task_is_overdue_false_done(self, overdue_task):
        overdue_task.start()
        overdue_task.complete()
        assert overdue_task.is_overdue is False   # selesai = bukan terlambat

    def test_task_days_until_deadline(self, task_with_deadline):
        assert task_with_deadline.days_until_deadline == 3

    def test_task_bool_active(self, simple_task):
        assert bool(simple_task) is True

    def test_task_bool_done(self, simple_task):
        simple_task.start()
        simple_task.complete()
        assert bool(simple_task) is False

    def test_task_contains(self, simple_task):
        assert "python" in simple_task
        assert "Java" not in simple_task

    def test_task_equality(self):
        t1 = Task("A", "Kuliah")
        t2 = Task("A", "Kuliah")
        assert t1 != t2   # ID berbeda

    def test_task_hash(self):
        t = Task("A", "Kuliah")
        task_set = {t}
        assert t in task_set

    def test_task_add_operator(self):
        t1 = Task("A", "Kuliah")
        t2 = Task("B", "Kuliah")
        result = t1 + t2
        assert len(result) == 2
        assert t1 in result and t2 in result

    def test_task_mul_operator(self):
        t = Task("A", "Kuliah")
        result = t * 3
        assert len(result) == 3

    def test_task_format_short(self, simple_task):
        output = format(simple_task, "short")
        assert "Belajar Python" in output

    def test_task_format_full(self, simple_task):
        output = format(simple_task, "full")
        assert "Kuliah" in output
        assert "Tinggi" in output

    def test_task_format_json(self, simple_task):
        output = format(simple_task, "json")
        data = json.loads(output)
        assert data["title"] == "Belajar Python"

    def test_task_format_invalid_spec(self, simple_task):
        with pytest.raises(ValueError):
            format(simple_task, "xml")

    def test_task_ordering(self):
        low = Task("Low", "Kuliah", Priority.LOW)
        high = Task("High", "Kuliah", Priority.HIGH)
        assert high < low   # prioritas tinggi = urutan lebih kecil (muncul duluan)

    def test_task_tags(self, simple_task):
        simple_task.add_tag("oop")
        simple_task.add_tag("Python")
        assert "oop" in simple_task.tags
        assert "python" in simple_task.tags   # lowercase
        simple_task.remove_tag("oop")
        assert "oop" not in simple_task.tags

    def test_task_serialization(self, task_with_deadline):
        d = task_with_deadline.to_dict()
        t2 = Task.from_dict(d)
        assert t2.title == task_with_deadline.title
        assert t2.priority == task_with_deadline.priority

    def test_task_log_history(self, simple_task):
        simple_task.start()
        log = simple_task.get_log_history()
        assert any("STATE_CHANGE" in entry for entry in log)


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 4: RECURRING & SUBTASK
# ══════════════════════════════════════════════════════════════════════════════

class TestRecurringTask:
    def test_recurring_reset_after_complete(self):
        rt = RecurringTask("Laporan", "Kerja", interval_days=7,
                           deadline=date.today() + timedelta(days=7))
        rt.start()
        rt.complete()
        assert rt.status == TaskStatus.PENDING
        assert rt.recurrence_count == 1

    def test_recurring_deadline_advances(self):
        start_deadline = date.today() + timedelta(days=7)
        rt = RecurringTask("Test", "Kerja", interval_days=7, deadline=start_deadline)
        rt.start()
        rt.complete()
        assert rt.deadline == start_deadline + timedelta(days=7)

    def test_recurring_invalid_interval(self):
        with pytest.raises(TaskValidationError):
            RecurringTask("Test", "Kerja", interval_days=0)

    def test_recurring_type_label(self):
        rt = RecurringTask("Test", "Kerja", interval_days=3)
        assert "3" in rt.task_type_label()


class TestSubTask:
    def test_subtask_creation(self, simple_task):
        sub = SubTask("Sub 1", "Kuliah", parent_id=simple_task.task_id, order=1)
        assert sub.parent_id == simple_task.task_id
        assert sub.order == 1

    def test_subtask_type_label(self, simple_task):
        sub = SubTask("Sub", "Kuliah", parent_id=simple_task.task_id)
        assert "Sub-Task" in sub.task_type_label()


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 5: CATEGORY & DAFTAR KATEGORI
# ══════════════════════════════════════════════════════════════════════════════

class TestCategory:
    def test_category_creation(self):
        cat = Category("Kuliah", "📚", "#3498db")
        assert cat.name == "Kuliah"
        assert cat.icon == "📚"

    def test_category_equality_case_insensitive(self):
        c1 = Category("Kuliah")
        c2 = Category("kuliah")
        assert c1 == c2

    def test_category_equality_with_string(self):
        c = Category("Kuliah")
        assert c == "kuliah"

    def test_category_ordering(self):
        a = Category("Aaaa")
        z = Category("Zzzz")
        assert a < z

    def test_category_hash_in_set(self):
        c1 = Category("Kuliah")
        c2 = Category("kuliah")
        s = {c1, c2}
        assert len(s) == 1

    def test_category_validation_empty_name(self):
        with pytest.raises(TaskValidationError):
            Category("")

    def test_daftar_kategori_add(self):
        dl = DaftarKategori()
        dl.tambah(Category("Kuliah"))
        assert len(dl) == 1
        assert "kuliah" in dl

    def test_daftar_kategori_getitem(self):
        dl = DaftarKategori()
        dl.tambah(Category("Kuliah"))
        cat = dl["Kuliah"]
        assert cat.name == "Kuliah"

    def test_daftar_kategori_getitem_not_found(self):
        dl = DaftarKategori()
        with pytest.raises(CategoryNotFoundError):
            _ = dl["Tidak Ada"]

    def test_daftar_kategori_hapus(self):
        dl = DaftarKategori()
        dl.tambah(Category("Kuliah"))
        dl.hapus("Kuliah")
        assert "kuliah" not in dl

    def test_daftar_kategori_add_operator(self):
        dl1 = DaftarKategori()
        dl1.tambah(Category("Kuliah"))
        dl2 = DaftarKategori()
        dl2.tambah(Category("Kerja"))
        dl3 = dl1 + dl2
        assert len(dl3) == 2

    def test_daftar_kategori_iter(self):
        dl = DaftarKategori()
        dl.tambah(Category("Z"))
        dl.tambah(Category("A"))
        names = [c.name for c in dl]
        assert names == sorted(names)


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 6: DAFTAR TASK
# ══════════════════════════════════════════════════════════════════════════════

class TestDaftarTask:
    def test_tambah_dan_len(self):
        dl = DaftarTask()
        dl.tambah(Task("A", "Kuliah"))
        assert len(dl) == 1

    def test_duplicate_raises(self):
        dl = DaftarTask()
        t = Task("A", "Kuliah")
        dl.tambah(t)
        with pytest.raises(DuplicateTaskError):
            dl.tambah(t)

    def test_hapus_task(self):
        dl = DaftarTask()
        t = Task("A", "Kuliah")
        dl.tambah(t)
        dl.hapus(t.task_id)
        assert len(dl) == 0

    def test_hapus_not_found(self):
        dl = DaftarTask()
        with pytest.raises(TaskNotFoundError):
            dl.hapus("tidak-ada")

    def test_contains_by_id(self):
        dl = DaftarTask()
        t = Task("A", "Kuliah")
        dl.tambah(t)
        assert t.task_id in dl

    def test_contains_by_task(self):
        dl = DaftarTask()
        t = Task("A", "Kuliah")
        dl.tambah(t)
        assert t in dl

    def test_getitem(self):
        dl = DaftarTask()
        t = Task("A", "Kuliah")
        dl.tambah(t)
        assert dl[t.task_id] == t

    def test_filter(self):
        dl = DaftarTask()
        t1 = Task("A", "Kuliah", Priority.HIGH)
        t2 = Task("B", "Kerja", Priority.LOW)
        dl.tambah(t1)
        dl.tambah(t2)
        high_only = dl.filter(lambda t: t.priority == Priority.HIGH)
        assert len(high_only) == 1

    def test_add_operator(self):
        dl1 = DaftarTask()
        dl2 = DaftarTask()
        t1 = Task("A", "Kuliah")
        t2 = Task("B", "Kuliah")
        dl1.tambah(t1)
        dl2.tambah(t2)
        combined = dl1 + dl2
        assert len(combined) == 2

    def test_sub_operator(self):
        dl1 = DaftarTask()
        dl2 = DaftarTask()
        t1 = Task("A", "Kuliah")
        t2 = Task("B", "Kuliah")
        dl1.tambah(t1)
        dl1.tambah(t2)
        dl2.tambah(t1)
        diff = dl1 - dl2
        assert len(diff) == 1
        assert t2 in diff

    def test_statistik(self):
        dl = DaftarTask()
        t = Task("A", "Kuliah")
        dl.tambah(t)
        t.start()
        t.complete()
        stats = dl.statistik()
        assert stats["total"] == 1
        assert stats["selesai"] == 1
        assert stats["persen_selesai"] == 100.0

    def test_urut_prioritas(self):
        dl = DaftarTask()
        low = Task("Low", "K", Priority.LOW)
        high = Task("High", "K", Priority.HIGH)
        dl.tambah(low)
        dl.tambah(high)
        ordered = dl.urut_prioritas()
        assert ordered[0].priority == Priority.HIGH

    def test_terlambat(self):
        dl = DaftarTask()
        past = Task("Past", "K", deadline=date.today() - timedelta(days=1))
        future = Task("Future", "K", deadline=date.today() + timedelta(days=1))
        dl.tambah(past)
        dl.tambah(future)
        overdue = dl.terlambat()
        assert len(overdue) == 1
        assert overdue[0].title == "Past"


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 7: NOTIFICATIONS
# ══════════════════════════════════════════════════════════════════════════════

class TestNotifications:
    def test_console_notifier(self, capsys):
        n = ConsoleNotifier()
        n.send("Test pesan", "info")
        captured = capsys.readouterr()
        assert "Test pesan" in captured.out

    def test_email_notifier_logs(self):
        n = EmailNotifier("user@test.com")
        n.send("Halo", "success")
        assert len(n.sent_log) == 1
        assert n.sent_log[0]["to"] == "user@test.com"

    def test_log_file_notifier(self, tmp_path):
        fp = str(tmp_path / "test.log")
        n = LogFileNotifier(fp)
        n.send("Tes log", "warning")
        with open(fp, "r") as f:
            content = f.read()
        assert "Tes log" in content

    def test_notification_manager_multiple_channels(self, capsys):
        email_n = EmailNotifier("a@b.com")
        nm = NotificationManager([ConsoleNotifier(), email_n])
        nm.notify("Multi channel", "info")
        assert len(email_n.sent_log) == 1
        assert "Multi channel" in capsys.readouterr().out

    def test_notification_manager_add_channel(self):
        nm = NotificationManager([])
        nm.tambah_notifier(ConsoleNotifier())
        assert "ConsoleNotifier" in nm.active_channels

    def test_notification_manager_handles_failure(self):
        """Notifier yang gagal tidak mematikan notifier lain."""
        class BrokenNotifier(ConsoleNotifier):
            def send(self, msg, level="info"):
                raise RuntimeError("Rusak")
        nm = NotificationManager([BrokenNotifier(), EmailNotifier("x@y.com")])
        # Tidak boleh raise
        nm.notify("Test", "info")


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 8: REPORTS
# ══════════════════════════════════════════════════════════════════════════════

class TestReports:
    def _make_tasks(self):
        t1 = Task("Task A", "Kuliah", Priority.HIGH)
        t1.start(); t1.complete()
        t2 = Task("Task B", "Kerja", Priority.MEDIUM)
        return [t1, t2]

    def test_text_report(self):
        tasks = self._make_tasks()
        rpt = TextReportStrategy().generate(tasks)
        assert "Task A" in rpt
        assert "Selesai" in rpt

    def test_csv_report(self):
        tasks = self._make_tasks()
        rpt = CSVReportStrategy().generate(tasks)
        assert "Task A" in rpt
        assert "," in rpt

    def test_summary_report(self):
        tasks = self._make_tasks()
        rpt = SummaryReportStrategy().generate(tasks)
        assert "Kuliah" in rpt

    def test_report_generator_strategy_switch(self):
        tasks = self._make_tasks()
        gen = ReportGenerator(TextReportStrategy())
        gen.set_strategy(CSVReportStrategy())
        assert gen.strategy_name == "CSVReportStrategy"
        output = gen.generate(tasks)
        assert "," in output

    def test_empty_tasks_report(self):
        rpt = TextReportStrategy().generate([])
        assert "tidak ada" in rpt.lower()


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 9: TODO MANAGER
# ══════════════════════════════════════════════════════════════════════════════

class TestTodoManager:
    def test_manager_init(self, manager):
        assert manager.nama == "Test Workspace"
        assert manager.jumlah_kategori >= 5   # default categories

    def test_buat_task(self, manager):
        tid = manager.buat_task("Belajar", "Kuliah", Priority.HIGH)
        assert manager.jumlah_task == 1
        task = manager.semua_task()[0]
        assert task.task_id == tid

    def test_edit_task(self, manager):
        tid = manager.buat_task("Lama", "Kuliah")
        manager.edit_task(tid, title="Baru", priority=Priority.URGENT)
        task = manager.semua_task()[0]
        assert task.title == "Baru"
        assert task.priority == Priority.URGENT

    def test_hapus_task(self, manager):
        tid = manager.buat_task("Hapus Ini", "Kuliah")
        manager.hapus_task(tid)
        assert manager.jumlah_task == 0

    def test_state_transitions_via_manager(self, manager):
        tid = manager.buat_task("State Test", "Kuliah")
        manager.mulai_task(tid)
        manager.selesaikan_task(tid)
        task = manager.semua_task()[0]
        assert task.status == TaskStatus.DONE

    def test_batalkan_task(self, manager):
        tid = manager.buat_task("Cancel Test", "Kuliah")
        manager.batalkan_task(tid)
        task = manager.semua_task()[0]
        assert task.status == TaskStatus.CANCELLED

    def test_task_not_found(self, manager):
        with pytest.raises(TaskNotFoundError):
            manager.mulai_task("tidak-ada")

    def test_tambah_kategori(self, manager):
        before = manager.jumlah_kategori
        manager.tambah_kategori("Hobi", "🎮", "#1abc9c")
        assert manager.jumlah_kategori == before + 1

    def test_auto_create_category(self, manager):
        manager.buat_task("Test", "Kategori Baru Sekali")
        cats = [c.name for c in manager.daftar_kategori()]
        assert "Kategori Baru Sekali" in cats

    def test_statistik(self, manager_with_tasks):
        manager, t1, t2, t3 = manager_with_tasks
        manager.mulai_task(t1)
        manager.selesaikan_task(t1)
        stats = manager.statistik()
        assert stats["total"] == 3
        assert stats["selesai"] == 1

    def test_cari_task(self, manager_with_tasks):
        manager, t1, t2, t3 = manager_with_tasks
        results = manager.cari_task("Task A")
        assert len(results) >= 1

    def test_laporan_text(self, manager_with_tasks):
        manager, *_ = manager_with_tasks
        rpt = manager.laporan()
        assert "Task A" in rpt

    def test_simpan_dan_muat(self, manager_with_tasks, tmp_path):
        manager, t1, t2, t3 = manager_with_tasks
        filepath = str(tmp_path / "todo_test.json")
        manager.simpan(filepath)
        assert os.path.exists(filepath)
        # Muat ke manager baru
        nm2 = NotificationManager([])
        mgr2 = TodoManager("New", notifier=nm2)
        mgr2.muat(filepath)
        assert mgr2.jumlah_task >= 3

    def test_buat_recurring_task(self, manager):
        tid = manager.buat_recurring_task("Laporan Mingguan", "Kerja", interval_days=7)
        task = manager.semua_task()[0]
        assert isinstance(task, RecurringTask)
        assert task.task_id == tid

    def test_buat_subtask(self, manager):
        parent_id = manager.buat_task("Parent", "Kuliah")
        sub_id = manager.buat_subtask("Sub 1", parent_id, order=1)
        tasks = manager.semua_task()
        assert len(tasks) == 2

    def test_isinstance_hierarchy(self):
        t = Task("A", "K")
        rt = RecurringTask("B", "K")
        st = SubTask("C", "K", parent_id="fake")
        from src.tasks import BaseTask
        assert isinstance(t, Task)
        assert isinstance(t, BaseTask)
        assert isinstance(rt, Task)
        assert isinstance(rt, BaseTask)
        assert isinstance(st, Task)
        assert isinstance(st, BaseTask)

    def test_mro_verified(self):
        from src.tasks import BaseTask, Task, RecurringTask
        mro_names = [c.__name__ for c in RecurringTask.__mro__]
        assert "RecurringTask" in mro_names
        assert "Task" in mro_names
        assert "BaseTask" in mro_names


# ══════════════════════════════════════════════════════════════════════════════
# INTEGRATION TESTS (5 SKENARIO END-TO-END)
# ══════════════════════════════════════════════════════════════════════════════

class TestIntegration:
    """Skenario end-to-end yang merepresentasikan alur kerja nyata."""

    def test_skenario_1_alur_lengkap_task(self):
        """Skenario 1: Buat → Mulai → Selesaikan → Cek statistik."""
        nm = NotificationManager([])
        mgr = TodoManager("Skenario 1", notifier=nm)
        tid = mgr.buat_task("Selesaikan Skripsi", "Kuliah", Priority.URGENT,
                            deadline=date.today() + timedelta(days=30))
        mgr.mulai_task(tid)
        mgr.selesaikan_task(tid)
        stats = mgr.statistik()
        assert stats["selesai"] == 1
        assert stats["persen_selesai"] == 100.0

    def test_skenario_2_multiple_tasks_filter(self):
        """Skenario 2: Buat banyak task, filter per kategori dan status."""
        nm = NotificationManager([])
        mgr = TodoManager("Skenario 2", notifier=nm)
        for i in range(5):
            mgr.buat_task(f"Kuliah Task {i}", "Kuliah", Priority.MEDIUM)
        for i in range(3):
            mgr.buat_task(f"Kerja Task {i}", "Kerja", Priority.HIGH)
        kuliah = mgr.task_by_kategori("Kuliah")
        kerja = mgr.task_by_kategori("Kerja")
        assert len(kuliah) == 5
        assert len(kerja) == 3

    def test_skenario_3_recurring_task_multiple_cycles(self):
        """Skenario 3: RecurringTask melewati 3 siklus."""
        nm = NotificationManager([])
        mgr = TodoManager("Skenario 3", notifier=nm)
        start = date.today()
        tid = mgr.buat_recurring_task("Standup", "Kerja", interval_days=1,
                                      deadline=start)
        tasks = mgr.semua_task()
        rt: RecurringTask = tasks[0]
        for _ in range(3):
            rt.start()
            rt.complete()
        assert rt.recurrence_count == 3
        assert rt.status == TaskStatus.PENDING

    def test_skenario_4_notifikasi_multi_channel(self):
        """Skenario 4: Notifikasi ke console + email secara bersamaan."""
        email_n = EmailNotifier("user@test.com")
        nm = NotificationManager([ConsoleNotifier(), email_n])
        mgr = TodoManager("Skenario 4", notifier=nm)
        mgr.buat_task("Multi Notif Task", "Kerja")
        tid = mgr.semua_task()[0].task_id
        mgr.mulai_task(tid)
        mgr.selesaikan_task(tid)
        # Email harus menerima setidaknya 3 notifikasi (buat, mulai, selesai)
        assert len(email_n.sent_log) >= 3

    def test_skenario_5_laporan_3_format(self):
        """Skenario 5: Generate laporan dalam 3 format berbeda."""
        nm = NotificationManager([])
        mgr = TodoManager("Skenario 5", notifier=nm)
        mgr.buat_task("Task 1", "Kuliah", Priority.HIGH)
        mgr.buat_task("Task 2", "Kerja", Priority.LOW)
        text_rpt = mgr.laporan(TextReportStrategy())
        csv_rpt = mgr.laporan(CSVReportStrategy())
        summary_rpt = mgr.laporan(SummaryReportStrategy())
        assert "Task 1" in text_rpt
        assert "," in csv_rpt
        assert "Kuliah" in summary_rpt
        # Semua harus berbeda
        assert text_rpt != csv_rpt != summary_rpt

    def test_skenario_6_persistence(self, tmp_path):
        """Skenario 6: Simpan ke JSON dan muat ulang dengan data konsisten."""
        nm = NotificationManager([])
        mgr = TodoManager("Skenario 6", notifier=nm)
        tid = mgr.buat_task("Simpan Ini", "Kuliah", Priority.URGENT)
        mgr.mulai_task(tid)
        filepath = str(tmp_path / "data.json")
        mgr.simpan(filepath)
        mgr2 = TodoManager("New", notifier=nm)
        mgr2.muat(filepath)
        loaded_tasks = mgr2.semua_task()
        titles = [t.title for t in loaded_tasks]
        assert "Simpan Ini" in titles
