"""The electrician's snap and the cleaner at the hatch."""

from art_work_clothes import work_bust


def electrician(im, x, date, *, at_pier=False, released=False, turned=None):
    if turned is None:
        turned = date == 0
    return work_bust(im, x, "electrician", glance=not turned,
                     away=released or at_pier or (date == 1 and not turned))


def cleaner(im, x, date, *, turned=None):
    if turned is None:
        turned = date == 0
    return work_bust(im, x, "cleaner", glance=not turned)
