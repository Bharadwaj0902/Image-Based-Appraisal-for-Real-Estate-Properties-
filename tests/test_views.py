"""Run selected straight-line view bodies from the three archived Django excerpts.

The archived files lost their indentation. Read individual functions with no
nested blocks and indent their bodies once. Never import the full text files,
execute their top-level code or call external mapping services.
"""
import re
import unittest
from pathlib import Path
from textwrap import indent
from types import SimpleNamespace
from unittest.mock import Mock, sentinel

ROOT = Path(__file__).resolve().parents[1]
ARCHIVES = {
    "agent": "527.py.txt",
    "buyer": "527(2),py.txt",
    "seller": "527(3).py.txt",
}
VIEWS = {
    "agent": {"home", "updatereq", "makerequest", "chat"},
    "buyer": {"requestedprops", "chat"},
    "seller": {"home"},
}


def excerpt(role, name):
    if name not in VIEWS[role]:
        raise ValueError("Only the selected single-block views are supported")
    source = (ROOT / ARCHIVES[role]).read_text(encoding="utf-8-sig")
    lines = source.splitlines()
    matches = [i for i, line in enumerate(lines) if line.startswith(f"def {name}(")]
    if len(matches) != 1:
        raise ValueError(f"Expected one {role}.{name} in the archive")
    start = matches[0]
    body = []
    for line in lines[start + 1:]:
        if line.startswith(("@", "def ", "class ")):
            break
        if line.strip():
            body.append(line)
    return lines[start - 1], lines[start] + "\n" + indent("\n".join(body), "    ")


class ArchivedViewTests(unittest.TestCase):
    def setUp(self):
        self.request = SimpleNamespace(user=sentinel.current_user)
        self.api = {name: Mock(name=name) for name in (
            "render", "redirect", "get_object_or_404", "PropertyDetails",
            "PropertyRequests", "Profile"
        )}

    def run_view(self, role, name, *args):
        _, source = excerpt(role, name)
        # Compile only the selected definition with mocked Django dependencies.
        module = {"__builtins__": {}, **self.api}
        exec(compile(source, f"{ARCHIVES[role]}:{name}", "exec"), module)
        return module[name](self.request, *args)

    def test_selected_views_declare_login_required(self):
        # This checks the archived declarations, not Django's runtime enforcement.
        for role, names in VIEWS.items():
            for name in sorted(names):
                with self.subTest(role=role, name=name):
                    decorator, _ = excerpt(role, name)
                    self.assertRegex(decorator, re.compile(r"""^@login_required\(login_url=['"]/login/['"]\)$"""))

    def test_agent_home_lists_properties(self):
        result = self.run_view("agent", "home")
        query = self.api["PropertyDetails"].objects.all
        query.assert_called_once_with()
        self.api["render"].assert_called_once_with(
            self.request, "agent/index.html", {"prop_list": query.return_value})
        self.assertIs(result, self.api["render"].return_value)

    def test_seller_home_filters_by_current_user(self):
        self.run_view("seller", "home")
        query = self.api["PropertyDetails"].objects.filter
        query.assert_called_once_with(user=self.request.user)
        self.api["render"].assert_called_once_with(
            self.request, "seller/index.html", {"prop_list": query.return_value})

    def test_buyer_requests_are_scoped_to_current_user(self):
        self.run_view("buyer", "requestedprops")
        query = self.api["PropertyRequests"].objects.filter
        query.assert_called_once_with(user=self.request.user)
        query.return_value.select_related.assert_called_once_with()
        self.api["render"].assert_called_once_with(
            self.request, "buyer/requestedprops.html",
            {"req_prop": query.return_value.select_related.return_value})

    def test_agent_marks_request_sold_and_redirects(self):
        result = self.run_view("agent", "updatereq", 42)
        lookup = self.api["PropertyRequests"].objects.get
        lookup.assert_called_once_with(id=42)
        self.assertEqual(lookup.return_value.status, "sold")
        lookup.return_value.save.assert_called_once_with()
        self.api["redirect"].assert_called_once_with("agents:buyerrequests")
        self.assertIs(result, self.api["redirect"].return_value)

    def test_agent_assignment_updates_one_field(self):
        lookup = self.api["get_object_or_404"]
        self.run_view("agent", "makerequest", 17, 23)
        lookup.assert_called_once_with(self.api["PropertyDetails"], pk=17)
        self.assertEqual(lookup.return_value.agents, 23)
        lookup.return_value.save.assert_called_once_with(update_fields=["agents"])
        self.api["redirect"].assert_called_once_with("agents:home")

    def test_failed_property_lookup_stops_assignment(self):
        lookup = self.api["get_object_or_404"]
        lookup.side_effect = LookupError("Missing property")
        with self.assertRaises(LookupError):
            self.run_view("agent", "makerequest", 17, 23)
        lookup.return_value.save.assert_not_called()
        self.api["redirect"].assert_not_called()

    def test_buyer_chat_offers_agent_profiles(self):
        self.run_view("buyer", "chat")
        query = self.api["Profile"].objects.filter
        query.assert_called_once_with(user_type="AG")
        self.api["render"].assert_called_once_with(
            self.request, "buyer/chats.html", {"prof": query.return_value, "chatcheck": False})

    def test_agent_chat_excludes_agent_profiles(self):
        self.run_view("agent", "chat")
        query = self.api["Profile"].objects.all.return_value.exclude
        query.assert_called_once_with(user_type="AG")
        self.api["render"].assert_called_once_with(
            self.request, "agent/chat.html", {"prof": query.return_value, "chatcheck": False})


if __name__ == "__main__":
    unittest.main()
