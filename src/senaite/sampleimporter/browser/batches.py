# -*- coding: utf-8 -*-
"""Batch listings with links to the imports that reference each batch."""

from bika.lims import api
from bika.lims.browser.batchfolder import BatchFolderContentsView
from bika.lims.browser.client.views.batches import ClientBatchesView
from senaite.sampleimporter import senaiteMessageFactory as _
from senaite.sampleimporter.batch import get_batch_imports
from senaite.sampleimporter.batch import get_import_links


class ImportsColumnMixin(object):

    def __init__(self, context, request):
        super(ImportsColumnMixin, self).__init__(context, request)
        self.columns["Import"] = {"title": _("Import"), "sortable": False}
        self.columns["Creator"] = {"title": _("Creator"), "sortable": False}
        for state in self.review_states:
            columns = list(state["columns"])
            columns.insert(columns.index("Title") + 1, "Import")
            columns.insert(columns.index("Import") + 1, "Creator")
            state["columns"] = columns

    def folderitem(self, obj, item, index):
        item = super(ImportsColumnMixin, self).folderitem(obj, item, index)
        batch = api.get_object(obj)
        item["Creator"] = batch.Creator()
        imports = get_batch_imports(batch)
        item["Import"] = u", ".join(
            api.safe_unicode(api.get_title(obj)) for obj in imports)
        item["replace"]["Import"] = get_import_links(imports)
        return item


class BatchImportsView(ImportsColumnMixin, BatchFolderContentsView):
    """Site-wide batch listing."""


class ClientBatchImportsView(ImportsColumnMixin, ClientBatchesView):
    """Client batch listing."""
