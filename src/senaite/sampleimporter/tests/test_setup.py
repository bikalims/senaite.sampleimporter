# -*- coding: utf-8 -*-
#
# This file is part of SENAITE.SAMPLEIMPORTER.
#
# SENAITE.CORE.LISTING is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by the Free
# Software Foundation, version 2.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE. See the GNU General Public License for more
# details.
#
# You should have received a copy of the GNU General Public License along with
# this program; if not, write to the Free Software Foundation, Inc., 51
# Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.
#
# Copyright 2019 by it's authors.
# Some rights reserved, see README and LICENSE.

from senaite.sampleimporter import PRODUCT_NAME
from Products.CMFPlone.utils import get_installer
from senaite.sampleimporter.tests.base import SimpleTestCase


class TestSetup(SimpleTestCase):
    """Test Setup
    """

    def test_is_bika_lims_installed(self):
        qi = get_installer(self.portal, self.request)
        self.assertTrue(qi.is_product_installed("senaite.core"))

    def test_is_senaite_sampleimporter_installed(self):
        qi = get_installer(self.portal, self.request)
        self.assertTrue(qi.is_product_installed(PRODUCT_NAME))

    def test_uninstall_and_reinstall(self):
        portal = self.portal
        qi = get_installer(portal, self.request)
        self.assertTrue(qi.uninstall_product(PRODUCT_NAME))
        self.assertFalse(qi.is_product_installed(PRODUCT_NAME))
        self.assertNotIn("SampleImport", portal.portal_types.objectIds())
        client = portal.portal_types.getTypeInfo("Client")
        self.assertNotIn("SampleImport", client.allowed_content_types)
        actions = portal.portal_actions.object.objectIds()
        self.assertNotIn("sampleimports", actions)
        self.assertNotIn("senaite_sampleimporter_workflow",
                         portal.portal_workflow.objectIds())
        self.assertNotIn("SampleImport", [
            row.get("portal_type") for row in portal.setup.getIDFormatting()])
        qi.install_product(PRODUCT_NAME)
        self.assertTrue(qi.is_product_installed(PRODUCT_NAME))
        self.assertIn("SampleImport", portal.portal_types.objectIds())


def test_suite():
    from unittest import TestSuite, makeSuite
    suite = TestSuite()
    suite.addTest(makeSuite(TestSetup))
    return suite
