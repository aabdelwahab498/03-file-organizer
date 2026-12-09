# -*- coding: utf-8 -*-
"""بيخلّي الحزمة تشتغل بالأمر: python -m fileorg"""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
