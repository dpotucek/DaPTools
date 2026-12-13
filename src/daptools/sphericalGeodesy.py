#!/usr/bin/python
# -*- coding: utf-8 -*-
'''
sphericalGeodesy - great-circle calculations on a spherical Earth.

Functional API:
    haversine_distance(lat1, lon1, lat2, lon2)  -> distance in km
    calculate_bearing(lat1, lon1, lat2, lon2)   -> initial bearing in degrees
    destination_point(lat, lon, bearing, dist)  -> (lat, lon) after dist km

Object API (kept for backwards compatibility):
    GreatCircleTrackSpherical(lat1, lon1, lat2, lon2)

All formulae assume a spherical earth (errors typically up to 0.3 % versus
the WGS-84 ellipsoid) - accurate enough for navigation estimation.

Created on 2015
@author: David Potucek
'''

import math

from .mathPhys import EARTH_RADIUS_KM, deg2rad, rad2deg, decimal2degree


def format_degrees(stupne, minuty, vteriny, kategorie='NA'):
    """Formats degrees, minutes, seconds into a DMS string.

    Negative coordinates are west/south. kategorie: 'lat', 'long' or 'NA'.
    """
    directions = {'lat': ('S', 'N'), 'long': ('W', 'E')}
    direction = ''
    if kategorie in directions:
        direction = directions[kategorie][0] if stupne <= 0 else directions[kategorie][1]
    elif kategorie != 'NA':
        raise ValueError("unknown parameter of latitude/longitude")
    return "{}\u00b0{}\'{:.2f}\"{}".format(stupne, minuty, vteriny, direction)


def format_degrees_tuple(degrees, kategorie='NA'):
    """Formats a (degrees, minutes, seconds) tuple via format_degrees."""
    if not 1 <= len(degrees) <= 3:
        raise ValueError("incorrect number of arguments")
    stupne = degrees[0]
    minuty = degrees[1] if len(degrees) > 1 else 0
    vteriny = degrees[2] if len(degrees) > 2 else 0
    return format_degrees(stupne, minuty, vteriny, kategorie)


def haversine_distance(lat1, lon1, lat2, lon2):
    """Great-circle distance between two points in kilometres (haversine formula).

    a = sin^2(dphi/2) + cos(phi1) * cos(phi2) * sin^2(dlambda/2)
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    d = R * c
    """
    phi1, phi2 = deg2rad(lat1), deg2rad(lat2)
    d_phi = deg2rad(lat2 - lat1)
    d_lambda = deg2rad(lon2 - lon1)

    a = (math.sin(d_phi / 2)) ** 2 + math.cos(phi1) * math.cos(phi2) * (math.sin(d_lambda / 2)) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_KM * c


def calculate_bearing(lat1, lon1, lat2, lon2):
    """Initial bearing (forward azimuth) from point 1 to point 2, degrees 0-360.

    theta = atan2(sin dlambda * cos phi2,
                  cos phi1 * sin phi2 - sin phi1 * cos phi2 * cos dlambda)
    """
    phi1, phi2 = deg2rad(lat1), deg2rad(lat2)
    d_lambda = deg2rad(lon2 - lon1)

    y = math.sin(d_lambda) * math.cos(phi2)
    x = (math.cos(phi1) * math.sin(phi2)) - (math.sin(phi1) * math.cos(phi2) * math.cos(d_lambda))
    return (rad2deg(math.atan2(y, x)) + 360) % 360


def destination_point(lat, lon, bearing, distance_km):
    """Destination point given start, initial bearing (degrees) and distance (km).

    phi2 = asin(sin phi1 * cos delta + cos phi1 * sin delta * cos theta)
    lambda2 = lambda1 + atan2(sin theta * sin delta * cos phi1,
                              cos delta - sin phi1 * sin phi2)
    where delta = distance / R (angular distance).
    """
    phi1 = deg2rad(lat)
    lam1 = deg2rad(lon)
    theta = deg2rad(bearing)
    delta = distance_km / EARTH_RADIUS_KM

    phi2 = math.asin(math.sin(phi1) * math.cos(delta) +
                     math.cos(phi1) * math.sin(delta) * math.cos(theta))
    lam2 = lam1 + math.atan2(math.sin(theta) * math.sin(delta) * math.cos(phi1),
                             math.cos(delta) - math.sin(phi1) * math.sin(phi2))
    return rad2deg(phi2), (rad2deg(lam2) + 540) % 360 - 180


class GreatCircleTrackSpherical:
    """Path from one point on earth to another on a spherical Earth.
    Both points are defined as a pair of coordinates (degrees).
    """

    def __init__(self, lat1, lon1, lat2, lon2):
        self.lat1 = lat1
        self.lon1 = lon1
        self.lat2 = lat2
        self.lon2 = lon2
        self.lat1r = deg2rad(lat1)
        self.lat2r = deg2rad(lat2)
        self.lon1r = deg2rad(lon1)
        self.lon2r = deg2rad(lon2)
        self.delta_lat = deg2rad(lat2 - lat1)
        self.delta_lon = deg2rad(lon2 - lon1)

    def calculate_distance(self):
        """Great-circle distance between the two points in km (haversine)."""
        a = (math.sin(self.delta_lat / 2)) ** 2 + \
            math.cos(self.lat1r) * math.cos(self.lat2r) * (math.sin(self.delta_lon / 2)) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return EARTH_RADIUS_KM * c

    def get_bearings(self):
        """(initial, final) bearing of the track in degrees.

        Final bearing is the bearing at the destination pointing along the
        arriving course: reverse-course bearing rotated by 180 degrees.
        """
        initial = self._initial_bearing(self.lat1r, self.lat2r, self.delta_lon)
        reverse = self._initial_bearing(self.lat2r, self.lat1r, self.delta_lon)
        final = (reverse + 180) % 360
        return initial, final

    @staticmethod
    def _initial_bearing(l1r, l2r, d_lon):
        """Service method: initial bearing between two radian points.

        theta = atan2(sin dlambda * cos phi2,
                      cos phi1 * sin phi2 - sin phi1 * cos phi2 * cos dlambda)
        """
        y = math.sin(d_lon) * math.cos(l2r)
        x = (math.cos(l1r) * math.sin(l2r)) - (math.sin(l1r) * math.cos(l2r) * math.cos(d_lon))
        return (rad2deg(math.atan2(y, x)) + 360) % 360

    def midpoint(self):
        """Half-way point along the great circle path, as (lat, lon) radians.

        Bx = cos phi2 * cos dlambda
        By = cos phi2 * sin dlambda
        phim = atan2(sin phi1 + sin phi2, sqrt((cos phi1 + Bx)^2 + By^2))
        lambdam = lambda1 + atan2(By, cos phi1 + Bx)
        """
        bx = math.cos(self.lat2r) * math.cos(self.delta_lon)
        by = math.cos(self.lat2r) * math.sin(self.delta_lon)
        lat_m = math.atan2(math.sin(self.lat1r) + math.sin(self.lat2r),
                           math.sqrt((math.cos(self.lat1r) + bx) ** 2 + by ** 2))
        lon_m = self.lon1r + math.atan2(by, math.cos(self.lat1r) + bx)
        return lat_m, lon_m

    def __str__(self):
        initial, final = self.get_bearings()
        mid_lat, mid_lon = self.midpoint()
        mid_lat_d = format_degrees_tuple(decimal2degree(rad2deg(mid_lat)))
        mid_lon_d = format_degrees_tuple(decimal2degree(rad2deg(mid_lon)))
        return ('Great circle track from [{}, {}] to [{}, {}];\n'
                'distance = {:.2f} km, initial bearing = {:.1f}, final bearing = {:.1f}\n'
                'midpoint = [{}, {}]').format(
            self.lat1, self.lon1, self.lat2, self.lon2,
            self.calculate_distance(), initial, final,
            mid_lat_d, mid_lon_d)


if __name__ == '__main__':
    # Demo: Prague -> Vienna
    track = GreatCircleTrackSpherical(50.0755, 14.4378, 48.2082, 16.3738)
    print(track)
