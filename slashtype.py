# -*- coding: utf-8 -*-
"""
Slashtype for Sublime Text 3 & 4.
Inline /keyword snippet completions, quick-panel insertion, selection saving,
and optional cloud sync with https://slashtype.co.
"""
import os
import threading
import webbrowser

import sublime
import sublime_plugin

from . import slashtype_core as core

SETTINGS_FILE = "Slashtype.sublime-settings"
_CACHE = {"snippets": None}


def _settings():
    return sublime.load_settings(SETTINGS_FILE)


def _api_base():
    return core.safe_api_base(_settings().get("api_base", core.DEFAULT_API_BASE))


def _get_snippets(force_reload=False):
    if force_reload or _CACHE["snippets"] is None:
        _CACHE["snippets"] = core.load_local_snippets()
    return _CACHE["snippets"]


def _context_for(view, region=None, body=""):
    file_path = view.file_name() or ""
    filename = os.path.basename(file_path) if file_path else (view.name() or "untitled")
    selection = view.substr(region) if region is not None and not region.empty() else ""
    clipboard = sublime.get_clipboard(16384) if "{clipboard}" in (body or "") else ""
    return {
        "filename": filename,
        "selection": selection,
        "clipboard": clipboard,
    }


def _escape_sublime_snippet(text):
    return str(text).replace("\\", "\\\\").replace("$", "\\$")


def plugin_loaded():
    _get_snippets(force_reload=True)
    key = core.load_api_key()
    if key:
        _sync_async(_api_base(), key, quiet=True)


def _sync_async(api_base, api_key, quiet=False):
    def worker():
        res = core.sync_library(api_base, api_key)
        if res.get("ok"):
            _CACHE["snippets"] = core.load_local_snippets()
            if not quiet:
                sublime.status_message("Slashtype: synced {0} snippets".format(res.get("count", 0)))
        elif not quiet:
            sublime.status_message("Slashtype: {0}".format(res.get("error", "sync failed")))

    t = threading.Thread(target=worker)
    t.daemon = True
    t.start()


class SlashtypeCompletionListener(sublime_plugin.EventListener):
    def on_query_completions(self, view, prefix, locations):
        if not locations or not _settings().get("enable_inline_completion", True):
            return None
        pt = locations[0]
        line_region = view.line(pt)
        line_prefix = view.substr(sublime.Region(line_region.a, pt))
        found = core.extract_trigger(line_prefix)
        if not found:
            return None
        kw_prefix, _ = found
        matches = [s for s in _get_snippets() if s["keyword"].startswith(kw_prefix)]
        if not matches:
            return None

        items = []
        for s in matches[:30]:
            expanded = core.expand_placeholders(s["text"], _context_for(view, body=s["text"]))
            label = "{0}\t{1}".format(s["keyword"], s["name"])
            # Sublime replaces from the slash or word prefix depending on word_separators;
            # strip leading '/' when prefix does not include '/' so no double slash is inserted.
            insertion = _escape_sublime_snippet(expanded)
            if hasattr(sublime, "CompletionItem"):
                items.append(
                    sublime.CompletionItem(
                        trigger=s["keyword"],
                        annotation=s["name"],
                        completion=insertion,
                        completion_format=sublime.COMPLETION_FORMAT_SNIPPET,
                        kind=sublime.KIND_SNIPPET,
                    )
                )
            else:
                items.append((label, insertion))
        return items


class SlashtypeExpandAtCaretCommand(sublime_plugin.TextCommand):
    def run(self, edit):
        snippets = {s["keyword"]: s for s in _get_snippets()}
        expanded_any = False
        regions = list(self.view.sel())
        for region in reversed(regions):
            pt = region.end()
            line_region = self.view.line(pt)
            line_prefix = self.view.substr(sublime.Region(line_region.a, pt))
            found = core.extract_trigger(line_prefix)
            if not found:
                continue
            kw, start_col = found
            snippet = snippets.get(kw)
            if not snippet:
                continue
            replace_region = sublime.Region(line_region.a + start_col, pt)
            text = core.expand_placeholders(snippet["text"], _context_for(self.view, body=snippet["text"]))
            self.view.replace(edit, replace_region, text)
            expanded_any = True
        if not expanded_any:
            sublime.status_message("Slashtype: no matching /keyword at caret")


class SlashtypeInsertSnippetCommand(sublime_plugin.TextCommand):
    def run(self, edit):
        snippets = _get_snippets(force_reload=True)
        if not snippets:
            sublime.status_message("Slashtype: no snippets available")
            return
        rows = [[s["keyword"] + " — " + s["name"], s["text"].replace("\n", " ")[:90]] for s in snippets]

        def on_done(index):
            if index < 0:
                return
            chosen = snippets[index]
            self.view.run_command("slashtype_insert_snippet_text", {"text": chosen["text"]})

        self.view.window().show_quick_panel(rows, on_done)


class SlashtypeInsertSnippetTextCommand(sublime_plugin.TextCommand):
    def run(self, edit, text=""):
        for region in reversed(list(self.view.sel())):
            expanded = core.expand_placeholders(text, _context_for(self.view, region=region, body=text))
            self.view.replace(edit, region, expanded)


class SlashtypeSaveSnippetCommand(sublime_plugin.TextCommand):
    def run(self, edit):
        window = self.view.window()
        if not window:
            return
        sel_text = ""
        for region in self.view.sel():
            if not region.empty():
                sel_text = self.view.substr(region)
                break

        def on_keyword(raw_kw):
            kw = core.validate_keyword(raw_kw)
            if not kw:
                sublime.error_message("Slashtype: keyword must start with / (e.g. /reply) and use 2-40 letters, numbers, dots, hyphens, or underscores.")
                return

            def on_name(name):
                title = (name or kw[1:]).strip() or kw[1:]
                if sel_text:
                    self._save(kw, title, sel_text)
                else:
                    window.show_input_panel("Snippet body:", "", lambda body: self._save(kw, title, body), None, None)

            window.show_input_panel("Snippet title:", kw[1:].replace("-", " ").title(), on_name, None, None)

        window.show_input_panel("Slash keyword (e.g. /reply):", "/", on_keyword, None, None)

    def _save(self, kw, title, body):
        key = core.load_api_key()
        if key:
            def worker():
                res = core.push_snippet(_api_base(), key, kw, title, body)
                if res.get("ok"):
                    core.sync_library(_api_base(), key)
                    _CACHE["snippets"] = core.load_local_snippets()
                    sublime.status_message("Slashtype: saved {0} to cloud library".format(kw))
                else:
                    sublime.status_message("Slashtype: {0}".format(res.get("error", "save failed")))

            t = threading.Thread(target=worker)
            t.daemon = True
            t.start()
        else:
            res = core.add_local_snippet(kw, title, body)
            if res.get("ok"):
                _CACHE["snippets"] = core.load_local_snippets()
                sublime.status_message("Slashtype: saved {0} locally ({1}/{2})".format(kw, res["count"], core.FREE_SNIPPET_LIMIT))
            else:
                sublime.error_message(res.get("error", "Could not save snippet."))


class SlashtypeConnectLibraryCommand(sublime_plugin.WindowCommand):
    def run(self):
        base = _api_base()
        webbrowser.open(base + "/app/keys?app=sublime")

        def on_key(raw_key):
            val = (raw_key or "").strip()
            if not val:
                return
            if not core.KEY_PATTERN.match(val):
                sublime.error_message("Slashtype: that does not look like a Slashtype app key (expected sla_...).")
                return

            def worker():
                res = core.sync_library(base, val)
                if res.get("ok"):
                    core.save_api_key(val)
                    _CACHE["snippets"] = core.load_local_snippets()
                    sublime.status_message("Slashtype: connected and synced {0} snippets".format(res.get("count", 0)))
                else:
                    sublime.error_message("Slashtype: could not verify key. " + str(res.get("error", "")))

            t = threading.Thread(target=worker)
            t.daemon = True
            t.start()

        self.window.show_input_panel("Paste your Slashtype app key (sla_...):", "", on_key, None, None)


class SlashtypeSyncLibraryCommand(sublime_plugin.WindowCommand):
    def run(self):
        key = core.load_api_key()
        if not key:
            sublime.status_message("Slashtype: not connected to a cloud library (run Slashtype: Connect Cloud Library)")
            return
        _sync_async(_api_base(), key, quiet=False)


class SlashtypeDisconnectLibraryCommand(sublime_plugin.WindowCommand):
    def run(self):
        if core.clear_api_key():
            sublime.status_message("Slashtype: disconnected cloud library (local offline snippets remain)")
        else:
            sublime.status_message("Slashtype: no cloud library was connected")


class SlashtypeOpenLibraryCommand(sublime_plugin.WindowCommand):
    def run(self):
        webbrowser.open(_api_base() + "/app")
