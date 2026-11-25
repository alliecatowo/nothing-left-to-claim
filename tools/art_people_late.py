"""The bus driver's rain shell and Leon’s mended overshirt at the hatch."""

from art_work_clothes import work_bust


def miri(im, x, date):
    return work_bust(im, x, "miri", glance=date != 2)


def leon(im, x, date):
    return work_bust(im, x, "leon", glance=date != 2)
