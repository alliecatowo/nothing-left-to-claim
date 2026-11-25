"""The florist's ribbon and the tourist's film camera."""

from art_work_clothes import work_bust


def flowers_boy(im, x, date, *, bouquet=True, smiling=False, turned=None):
    if turned is None:
        turned = date == 0
    # At the pier and after the second bow, his hands are finally empty.
    return work_bust(im, x, "flower-boy", glance=not turned, away=not bouquet)


def tourist(im, x, date, *, turned=None):
    if turned is None:
        turned = date == 0
    # By her last call she has hung the camera on its hook and tips her
    # glasses down to look for the chip on the underside of the ornament.
    return work_bust(im, x, "tourist", glance=not turned, away=date == 2)
