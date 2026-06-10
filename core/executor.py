"""
core/executor.py
─────────────────
Action Executor — AI tomonidan parse qilingan buyruqni
tegishli skill funksiyasiga yo'naltiradi.

Barcha actionlar shu yerda ro'yxatga olingan.
"""

from rich.console import Console
import skills.file_manager as fm
import skills.system_control as sc
import skills.browser_control as bc

console = Console()


class Executor:
    """Parsed action → skill function."""

    # action nomi → (funksiya, params_mapping)
    DISPATCH: dict = {
        # ── Fayl boshqaruv ─────────────────────────────
        "list_files":    (fm.list_files,    {"path": "path"}),
        "create_file":   (fm.create_file,   {"path": "path", "content": "content"}),
        "create_folder": (fm.create_folder, {"path": "path"}),
        "delete_file":   (fm.delete_file,   {"path": "path"}),
        "rename_file":   (fm.rename_file,   {"from_path": "from", "to_path": "to"}),
        "move_file":     (fm.move_file,     {"from_path": "from", "to_path": "to"}),
        "copy_file":     (fm.copy_file,     {"from_path": "from", "to_path": "to"}),
        "read_file":     (fm.read_file,     {"path": "path"}),
        "open_file":     (fm.open_file,     {"path": "path"}),
        "find_files":    (fm.find_files,    {"name": "name", "in_path": "in"}),
        "get_file_info": (fm.get_file_info, {"path": "path"}),

        # ── Ilova boshqaruv ────────────────────────────
        "open_app":      (sc.open_app,      {"name": "name"}),
        "close_app":     (sc.close_app,     {"name": "name"}),
        "kill_process":  (sc.kill_process,  {"name": "name"}),
        "list_processes":(sc.list_processes,{}),

        # ── Tizim ──────────────────────────────────────
        "system_info":   (sc.system_info,   {}),
        "cpu_usage":     (sc.cpu_usage,     {}),
        "memory_usage":  (sc.memory_usage,  {}),
        "disk_usage":    (sc.disk_usage,    {"path": "path"}),
        "take_screenshot":(sc.take_screenshot,{"path":"path"}),
        "shutdown":      (sc.shutdown,      {"delay": "delay"}),
        "restart":       (sc.restart,       {"delay": "delay"}),

        # ── Brauzer boshqaruv ──────────────────────────
        "open_website":  (bc.open_website,  {"name": "name"}),
        "youtube_open":  (bc.youtube_open,  {"query": "query"}),
        "youtube_search":(bc.youtube_search,{"query": "query"}),
        "youtube_play":  (bc.youtube_play,  {"query": "query"}),
        "google_search": (bc.google_search, {"query": "query"}),
        "yandex_search": (bc.yandex_search, {"query": "query"}),
        "maps_search":   (bc.maps_search,   {"location": "location"}),
        "translate_text":(bc.translate_text,{"text": "text", "to_lang": "to_lang"}),
        "open_new_tab":  (bc.open_new_tab,  {"url": "url"}),
    }

    def execute(self, action: str, params: dict) -> str:
        """
        Action'ni bajaradi.
        Returns: natija matni (speaker va console uchun).
        """
        if action in ("chat", "unknown"):
            return ""  # Brain.think() response'i ishlatiladi

        entry = self.DISPATCH.get(action)
        if not entry:
            return f"⚠️  Noma'lum action: '{action}'"

        func, param_map = entry

        # params dict'dan kerakli argumentlarni chiqarib olish
        kwargs = {}
        for arg_name, param_key in param_map.items():
            if param_key in params and params[param_key] is not None:
                kwargs[arg_name] = params[param_key]

        try:
            result = func(**kwargs)
            return result or "✅ Bajarildi."
        except TypeError as e:
            return f"❌ Parametr xatosi: {e}"
        except Exception as e:
            console.print_exception(show_locals=False)
            return f"❌ Xato yuz berdi: {e}"
