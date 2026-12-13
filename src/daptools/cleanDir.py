#!/usr/bin/python
# -*- coding: utf-8 -*-
'''
cleanDir
Clears files of following types: *.aux, *.log, *.gz produced by LaTeX.
Dir location is specified in __path__ 

Created on 18/05/2017, 13:14

@author: David Potucek
'''

import os

from .myTools import tree_walker, get_file_extension

__koncovky__ = ('aux', 'log', 'gz')


def filter_files(soubory):
    output = []
    for name in soubory:
        _, ext = get_file_extension(name)  # Extract extension once
        if ext in __koncovky__:
            output.append(name)
    return output


if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else '.'
    files = tree_walker(target, False)
    to_remove = filter_files(files)
    for name in to_remove:
        os.remove(name)
        print('removed {}'.format(name))
    print('Done, {} files removed.'.format(len(to_remove)))
