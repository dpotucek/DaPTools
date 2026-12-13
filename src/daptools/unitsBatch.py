#!/usr/bin/python
# -*- coding: utf-8 -*-
"""converts inches in textual representation to millimeters.
Works even with inches in fraction.
Allows batch conversion:
input: text file input.txt with one number on line
output: text file output.txt with two numbers on line; first in, second mm.
"""

import csv

__DEBUG = True
__inFile = "input.txt"
__outFile = "output.txt"


def parse_fraction(fraction):
    """ evaluates provided fraction to decadic number """
    if not check_fraction_validity(fraction):
        print("Error in fraction value, aborting")
        return 0
    delimiter = fraction.find('/')
    nominator = float(fraction[0:delimiter])
    denominator = float(fraction[delimiter + 1:])
    return nominator / denominator


def check_fraction_validity(fraction):
    first = fraction.find('/')  # check for double /
    rest = fraction[first + 1:]
    if rest.find('/') != -1:
        return False
    return True


def parse_number(line):
    value = 0
    try:
        if line.find('/') >= 0:
            value = parse_fraction(line)
        else:
            value = float(line)
        return value
    except ValueError:
        print("Invalid number %s" % (line))


def parse_csv(line):
    reader = csv.reader([line], delimiter=',')
    return next(reader)


def read_file(path=__inFile):
    """Reads a comma delimited file and converts fields to values.
    Lines starting with '#' and empty lines are skipped.
    Returns a list of rows containing float values."""
    numbers = []
    with open(path) as f:
        for line in f:
            if line.startswith('#') or not line.strip():
                continue
            row = [parse_number(value) for value in parse_csv(line)]
            numbers.append(row)
    return numbers


def process_convert(values, path=__outFile):
    """Converts inch values (floats) to millimeters and writes one row per line."""
    from .myTools import convert_in_2_mm
    with open(path, 'w') as f:
        for row in values:
            out_row = [str(convert_in_2_mm(val)) for val in row]
            f.write(', '.join(out_row))
            f.write('\n')
            if __DEBUG:
                print(out_row)


if __name__ == "__main__":
    values = read_file()  # reads input file and returns list of string lists
    print("file input.txt read")
    for row in values:
        print(row)
    process_convert(values)  # converts and writes to the output file
    print("file output.txt written")


