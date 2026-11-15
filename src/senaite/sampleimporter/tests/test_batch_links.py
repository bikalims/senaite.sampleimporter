# -*- coding: utf-8 -*-
"""Regression coverage for reverse import links on batch listings."""
import unittest

from Products.Archetypes.BaseObject import BaseObject
from senaite.sampleimporter.browser import batches


class ListingBase(object):
    def __init__(self, context, request):
        self.columns = {"Title": {}}
        self.review_states = [{"columns": ["Title"]}]

    def folderitem(self, obj, item, index):
        return item


class Listing(batches.ImportsColumnMixin, ListingBase):
    pass


class Import(BaseObject):
    portal_type = "SampleImport"

    def __init__(self, title):
        self.title = title

    def Title(self):
        return self.title

    def getId(self):
        return self.title

    def absolute_url(self):
        return "/imports/" + self.title


class Batch(BaseObject):
    portal_type = "Batch"

    def __init__(self, imports):
        self.imports = imports

    def getBRefs(self, relationship):
        assert relationship == "SampleImportBatch"
        return self.imports

    def Creator(self):
        return "batch.creator"


class TestBatchLinks(unittest.TestCase):
    def setUp(self):
        self.original = batches.api.security.check_permission
        batches.api.security.check_permission = lambda permission, obj: (
            obj.title != "hidden")
        self.addCleanup(self.restore_permission)
        self.listing = Listing(None, None)

    def restore_permission(self):
        batches.api.security.check_permission = self.original

    def render(self, imports):
        return self.listing.folderitem(Batch(imports), {"replace": {}}, 0)

    def test_import_column_follows_title(self):
        self.assertEqual(self.listing.review_states[0]["columns"],
                         ["Title", "Import", "Creator"])

    def test_creator_is_the_user_who_created_the_batch(self):
        item = self.render([Import("SI-1")])
        self.assertEqual(item["Creator"], "batch.creator")

    def test_batch_without_imports_has_empty_cell(self):
        item = self.render([])
        self.assertEqual(item["Import"], "")
        self.assertEqual(item["replace"]["Import"], "")

    def test_multiple_imports_link_to_their_views(self):
        item = self.render([Import("SI-2"), Import("SI-1"), Import("hidden")])
        self.assertEqual(item["Import"], "SI-1, SI-2")
        self.assertIn('href="/imports/SI-1/view"', item["replace"]["Import"])
        self.assertIn('href="/imports/SI-2/view"', item["replace"]["Import"])
        self.assertNotIn("hidden", item["replace"]["Import"])

