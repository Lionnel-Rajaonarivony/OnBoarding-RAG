"""Tests of the admin panel's logic: no database, no network, no model.

Run: python -m unittest discover tests
"""
import os
import shutil
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import httpx
import numpy as np
import pymupdf

from rag import admin, config, ingest, products, sources
from rag.loaders import flare_web, youtube
from rag.loaders.report import Report
from rag.loaders.web_page import page_lines
from rag.sources import SourceError


class Quiet(Report):
    def log(self, message):
        pass


class FakeStore:
    """Remembers documents like PostgresStore, in memory."""
    def __init__(self):
        self.docs = {}

    def doc_index(self, product):
        return dict(self.docs)

    def set_source(self, key, sid):
        self.docs[key] = (self.docs[key][0], sid)

    def replace_document(self, key, product, source_type, source, h, chunks, vectors, sid):
        self.docs[key] = (h, sid)

    def delete_documents(self, keys):
        for k in keys:
            del self.docs[k]

    def refresh_keyword_stats(self):
        pass


class TempProject(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.products = self.root / "products"
        shutil.copytree(ROOT / "products", self.products)
        for target, value in (("rag.config.ROOT", self.root), ("rag.config.PRODUCTS_DIR", self.products),
                              ("rag.config.UPLOADS_DIR", self.root / "data" / "uploads"),
                              ("rag.products.PRODUCTS_DIR", self.products), ("rag.ingest.ROOT", self.root),
                              ("rag.ingest.CACHE_DIR", self.root / "cache")):
            p = mock.patch(target, value)
            p.start()
            self.addCleanup(p.stop)

    def toml(self, name):
        return tomllib.loads((self.products / f"{name}.toml").read_text(encoding="utf-8"))

    def pdf(self, *pages, name="x.pdf", **save):
        f = self.root / name
        with pymupdf.open() as d:
            for text in pages:
                d.new_page().insert_text((50, 50), text)
            d.save(f, **save)
        return f


class Sources(TempProject):
    def link(self, product="CCLAS", url="https://example.com/a", title="A", kind="web_page", **options):
        with mock.patch("rag.sources.check_url", side_effect=lambda u: u):
            return sources.add_link(product, kind, title, url, options)

    def test_add_edit_delete_keeps_the_rest_of_the_file(self):
        f = self.products / "cclas.toml"
        before = f.read_bytes()
        sid = self.link()
        cfg = self.toml("cclas")
        self.assertEqual([s["type"] for s in cfg["sources"]], ["pdf", "flare", "youtube_playlist", "web_page"])
        self.assertIn("CHD", cfg["glossary"])
        self.assertIn(b"# Fixes for systematic errors", f.read_bytes())
        self.assertTrue(sources.update_source("CCLAS", sid, "B", {"selector": "main"}))
        self.assertEqual(self.toml("cclas")["sources"][3],
                         {"type": "web_page", "url": "https://example.com/a", "title": "B", "selector": "main"})
        self.assertFalse(sources.update_source("CCLAS", sid, "B", {}))
        sources.delete_source("CCLAS", sid)
        self.assertEqual(self.toml("cclas"), tomllib.loads(before.decode()))
        self.assertEqual(b"\r\n" in before, b"\r\n" in f.read_bytes())

    def test_same_source_twice_is_refused(self):
        self.link()
        with self.assertRaises(SourceError) as e:
            self.link()
        self.assertEqual(e.exception.status, 409)

    def test_product_lifecycle(self):
        sources.create_product("Studio RM", ["RM", "Studio RM"])
        self.assertEqual(self.toml("studio-rm"), {"product": "Studio RM", "aliases": ["RM"]})
        sid = self.link("Studio RM")
        sources.update_product("Studio RM", ["Studio"])
        self.assertEqual(self.toml("studio-rm")["aliases"], ["Studio"])
        self.assertEqual(len(self.toml("studio-rm")["sources"]), 1)
        sources.delete_source("Studio RM", sid)
        self.assertEqual(products.configs()["Studio RM"]["sources"], [])
        self.link("Studio RM")
        sources.delete_product("Studio RM")
        self.assertNotIn("Studio RM", products.names())

    def test_two_saves_at_the_same_time_are_both_seen(self):
        f = self.products / "cclas.toml"
        for title in ("A", "B", "C"):                    # same size, same modified time
            sid = sources.source_id(products.configs()["CCLAS"]["sources"][0])
            sources.update_source("CCLAS", sid, title, {})
            os.utime(f, ns=(10**18, 10**18))
            self.assertEqual(products.configs()["CCLAS"]["sources"][0]["title"], title)

    def test_file_held_by_another_program(self):
        f = self.products / "cclas.toml"
        with mock.patch("rag.sources.time.sleep"):
            with mock.patch("rag.sources.os.replace", side_effect=[PermissionError, PermissionError, None]) as r:
                self.link()                              # free at the third try
            self.assertEqual(r.call_count, 3)
            before = f.read_bytes()
            with mock.patch("rag.sources.os.replace", side_effect=PermissionError), \
                 self.assertRaises(SourceError) as e:
                self.link(url="https://example.com/b")
        self.assertEqual(e.exception.status, 409)
        self.assertEqual(f.read_bytes(), before)

    def test_bad_product_names(self):
        for name in ("", "all", "../x", "{product}", "cclas", "a" * 41):
            with self.subTest(name), self.assertRaises(SourceError):
                sources.create_product(name)

    def test_pages(self):
        self.assertEqual(sources.parse_pages("1, 3-5,4"), [1, 3, 4, 5])
        for bad in ("a", "5-3", "0", "1-"):
            with self.subTest(bad), self.assertRaises(SourceError):
                sources.parse_pages(bad)

    def test_addresses_of_the_server_itself_are_refused(self):
        for url in ("http://127.0.0.1:5432/", "http://localhost/x", "http://[::1]/", "http://169.254.169.254/",
                    "file:///etc/passwd", "ftp://example.com/", "example.com"):
            with self.subTest(url), self.assertRaises(SourceError):
                sources.check_url(url)

    def test_flare_home_page_address(self):
        base = "https://docs.example.com/X/Latest/"
        for url in (base, base + "index.htm", base[:-1], base + "Default.htm#top"):
            self.assertEqual(sources._flare_base(url), base)

    def test_upload_replace_delete(self):
        sid = sources.add_pdf("Fusion", self.pdf("hello"), r"..\..\My Guide (v2).pdf", "Guide", {})
        src = self.toml("fusion")["sources"][1]
        self.assertEqual(src, {"type": "pdf", "path": "data/uploads/fusion/My-Guide-v2.pdf",
                               "title": "Guide", "source_type": "docs"})
        second = sources.add_pdf("Fusion", self.pdf("other"), "My Guide (v2).pdf", "Guide 2", {})
        self.assertNotEqual(sid, second)
        sources.replace_pdf("Fusion", sid, self.pdf("new version"))
        with pymupdf.open(self.root / src["path"]) as d:
            self.assertIn("new version", d[0].get_text())
        sources.delete_source("Fusion", sid)
        self.assertFalse((self.root / src["path"]).exists())
        self.assertEqual(len(list((self.root / "data/uploads/fusion").iterdir())), 1)

    def test_only_uploaded_files_are_deleted(self):
        brochure = self.root / self.toml("cclas")["sources"][0]["path"]
        brochure.parent.mkdir(parents=True, exist_ok=True)
        brochure.write_bytes(b"x")
        sources.delete_source("CCLAS", sources.source_id(self.toml("cclas")["sources"][0]))
        self.assertTrue(brochure.exists())

    def test_unusable_pdfs_are_refused(self):
        fake = self.root / "fake.pdf"
        fake.write_bytes(b"MZ not a pdf")
        locked = self.pdf("secret", name="l.pdf", encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="u", owner_pw="o")
        for f, word in ((fake, "not a readable PDF"), (locked, "password"), (self.pdf("", name="s.pdf"), "no text")):
            with self.subTest(word), self.assertRaisesRegex(SourceError, word):
                sources.add_pdf("Fusion", f, "a.pdf", "A", {})
        self.assertEqual(len(self.toml("fusion")["sources"]), 1)


class Pruning(TempProject):
    BODY = "<div id='mc-main-content'><h1>{0}</h1><p>" + "Some useful documentation text. " * 5 + "</p></div>"

    def setUp(self):
        super().setUp()
        self.pages = {"A.htm": self.BODY.format("A"), "B.htm": self.BODY.format("B")}
        self.down = set()
        self.cfg = {"product": "P", "sources": [{"type": "flare", "base_url": "https://x.test/", "toc": "T.js", "title": "T"}]}
        self.store = FakeStore()

        def get(_fetcher, url):
            page = url.rsplit("/", 1)[-1]
            if page in self.down:
                raise httpx.ConnectTimeout("down")
            return self.pages.get(page, "")
        toc = lambda *_: [flare_web.TocEntry("/" + p, p, []) for p in ("A.htm", "B.htm")]
        for target, value in (("rag.loaders.flare_web.Fetcher.get", get), ("rag.loaders.flare_web.parse_toc", toc)):
            p = mock.patch(target, value)
            p.start()
            self.addCleanup(p.stop)
        self.run_ingest()

    def run_ingest(self, **kw):
        report = Quiet()
        stats = ingest.ingest_source(self.cfg, self.cfg["sources"][0], self.store, report=report,
                                     embed=lambda t: np.zeros((len(t), config.EMBED_DIM)), **kw)
        return stats, report.problems

    def test_page_removed_from_the_site_is_removed(self):
        self.assertEqual(len(self.store.docs), 2)
        self.pages["B.htm"] = ""
        self.assertEqual(self.run_ingest()[0]["removed"], 1)
        self.assertEqual(list(self.store.docs), ["P|https://x.test/A.htm"])

    def test_page_that_fails_to_download_is_kept(self):
        self.down = {"B.htm"}
        stats, problems = self.run_ingest()
        self.assertEqual((stats["removed"], len(problems), len(self.store.docs)), (0, 1, 2))

    def test_empty_source_raises_and_keeps_everything(self):
        self.pages = {}
        with self.assertRaises(ValueError):
            self.run_ingest()
        self.assertEqual(len(self.store.docs), 2)

    def test_other_sources_are_untouched(self):
        self.store.docs["P|other.pdf|p1"] = ("h", "another-source")
        self.pages["B.htm"] = ""
        self.run_ingest()
        self.assertIn("P|other.pdf|p1", self.store.docs)

    def test_stop(self):
        with self.assertRaises(ingest.Cancelled):
            self.run_ingest(cancelled=lambda: True)
        self.assertEqual(len(self.store.docs), 2)


class WebPage(unittest.TestCase):
    def test_main_content_without_selector(self):
        text = "Words of the article. " * 12
        self.assertEqual(page_lines(f"<body><nav>Menu</nav><main><p>{text}</p></main></body>"), [text.strip()])
        self.assertEqual(page_lines("<body><header>Top</header><div>Short page</div><footer>F</footer></body>"), ["Short page"])


class YouTube(TempProject):
    def test_rate_limit_stops_the_downloads_and_counts_the_videos(self):
        class IpBlocked(Exception):
            pass
        video = {"title": "Intro", "snippets": [{"text": "words " * 30, "start": 0, "duration": 60}]}
        report = Quiet()
        with mock.patch.object(youtube, "playlist_ids", return_value=list("abcd")), \
             mock.patch.object(youtube, "fetch_video", side_effect=[video, IpBlocked()]) as fetch:
            docs = list(youtube.load_youtube("X", {"url": "https://youtube.com/playlist?list=L"},
                                             self.root / "cache", report=report))
        self.assertEqual((len(docs), fetch.call_count, len(report.problems)), (1, 2, 1))
        self.assertIn("3 of 4 videos", report.problems[0])


class Access(unittest.TestCase):
    """The HTTP routes, without starting the server's background work."""
    def setUp(self):
        import warnings
        warnings.simplefilter("ignore")
        from starlette.testclient import TestClient
        from rag.api import app
        admin._failures.clear()
        admin._sessions.clear()
        self.client = TestClient(app)

    def test_every_admin_route_needs_the_password(self):
        with mock.patch.dict(os.environ, {"ADMIN_PASSWORD": "correct horse"}):
            n = 0
            for route in admin.router.routes:
                path = route.path.format(product="CCLAS", sid="x", job_id=1)
                for method in route.methods:
                    self.assertEqual(self.client.request(method, path).status_code, 401, (method, path))
                    n += 1
            self.assertGreater(n, 12)

    def test_locked_without_a_password(self):
        for value in ("", "short"):
            with mock.patch.dict(os.environ, {"ADMIN_PASSWORD": value}):
                self.assertFalse(self.client.get("/api/admin/session").json()["configured"])
                self.assertEqual(self.client.post("/api/admin/login", json={"password": value}).status_code, 503)

    def test_sign_in_and_out(self):
        with mock.patch.dict(os.environ, {"ADMIN_PASSWORD": "correct horse"}):
            self.assertEqual(self.client.post("/api/admin/login", json={"password": "wrong"}).status_code, 401)
            r = self.client.post("/api/admin/login", json={"password": "correct horse"})
            self.assertEqual(r.status_code, 204)
            self.assertIn("httponly", r.headers["set-cookie"].lower())
            self.assertIn("samesite=strict", r.headers["set-cookie"].lower())
            self.assertTrue(self.client.get("/api/admin/session").json()["signed_in"])
            old = self.client.cookies.get(admin.COOKIE)
            self.client.post("/api/admin/logout")
            self.client.cookies.set(admin.COOKIE, old, path="/api/admin")
            self.assertFalse(self.client.get("/api/admin/session").json()["signed_in"])

    def test_wrong_passwords_are_limited(self):
        with mock.patch.dict(os.environ, {"ADMIN_PASSWORD": "correct horse"}):
            codes = [self.client.post("/api/admin/login", json={"password": "x"}).status_code for _ in range(6)]
        self.assertEqual(codes, [401] * 5 + [429])


if __name__ == "__main__":
    unittest.main()
