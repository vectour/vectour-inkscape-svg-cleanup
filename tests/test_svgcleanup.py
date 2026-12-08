# coding=utf-8

import os
from glob import glob

from svgcleanup import SvgCleanup
from inkex.tester import ComparisonMixin, TestCase
from inkex.tester.inx import InxMixin


class TestSvgCleanup(ComparisonMixin, TestCase):
    compare_file = ["svg/svgcleanup.svg", "svg/vectour.svg"]
    effect_class = SvgCleanup
    comparisons = [()]
    # Unsupported shapes (text, image, use) warn on purpose.
    stderr_protect = False


class TestSvgCleanupInx(InxMixin, TestCase):
    def test_inx_file(self):
        for inx_file in glob(os.path.join(self._testdir(), '..', '*.inx')):
            self.assertInxIsGood(inx_file)
