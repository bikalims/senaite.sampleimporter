# -*- coding: utf-8 -*-
"""Read-only links from batches to their sample imports."""

from archetypes.schemaextender.field import ExtensionField
from archetypes.schemaextender.interfaces import IBrowserLayerAwareExtender
from archetypes.schemaextender.interfaces import IOrderableSchemaExtender
from bika.lims import api
from bika.lims.interfaces import IBatch
from bika.lims.utils import get_link
from Products.Archetypes.public import ComputedField
from Products.Archetypes.public import ComputedWidget
from senaite.sampleimporter import senaiteMessageFactory as _
from senaite.sampleimporter.interfaces import ISenaiteSampleImporterLayer
from zope.component import adapts
from zope.interface import implements


def get_batch_imports(batch):
    imports = [obj for obj in batch.getBRefs("SampleImportBatch")
               if api.security.check_permission("View", obj)]
    return sorted(imports, key=api.get_id)


def get_import_links(imports):
    return u", ".join(
        get_link(api.get_url(obj) + "/view",
                 api.safe_unicode(api.get_title(obj)))
        for obj in imports)


class BatchImportField(ExtensionField, ComputedField):

    def get(self, instance, **kwargs):
        return get_import_links(get_batch_imports(instance))


class BatchSchemaExtender(object):
    implements(IOrderableSchemaExtender, IBrowserLayerAwareExtender)
    adapts(IBatch)
    layer = ISenaiteSampleImporterLayer

    fields = [BatchImportField(
        "Import",
        # Archetypes only includes writeable fields on edit forms. The
        # computed widget has no input and ComputedField.set ignores writes.
        mode="rw",
        widget=ComputedWidget(
            label=_("Import"),
            visible={"view": "visible", "edit": "visible"},
        ),
    )]

    def __init__(self, context):
        self.context = context

    def getFields(self):
        return self.fields

    def getOrder(self, schematas):
        for names in schematas.values():
            if "title" in names and "Import" in names:
                names.remove("Import")
                names.insert(names.index("title") + 1, "Import")
        return schematas
