#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
fileHasher - vezme files z adresare (bez subdirs) a prejmenuje je tak, aby 
zacinaly v nahodnem poradi - predradi jim 3 cisla a prida pomlcku. 
Napr. 0007-oldFileName.xyz.
Pouzivam pro muziku.
Created on 27/04/2017, 07:26

@author: David Potucek
"""

import random

from .myTools import tree_walker, separate_full_path, rename_files, prepare_counter, strip_czech_chars

__IGNORE_NAMES__ = ('.DS_Store')    # ktere files vynechat
__REPLACE_CHARS__ = ('.', ' ', '-', '_') # ktere znaky vynechat na zacatku filename

def strip_first_alphanumeric(file_name, position=6):
    """odstrani z prvnich x znaku cisla a to co je v __REPLACE_CHARS__
    Funguje pouze na soubory s priponou, ty bez pripony zastavi cely program
    :param file_name name
    :param position - kolik znaku na zacatku prohledavat
    :return  nove jmeno"""
    import sys
    file_name = strip_czech_chars(file_name)
    try:
        index = file_name.rindex('.')    # najdu priponu
    except ValueError:
        print("ERROR: invalid filename, no extension found!")
        sys.exit(1)         # zastavujeme, pres validace proslo neco co nemelo!
    ext = file_name[index:]
    file_name = file_name[:index]
    name_str = file_name[:position]
    rest_str = file_name[position:]
    result = ''.join(i for i in name_str if not (i.isdigit() or i in __REPLACE_CHARS__))
    result = result + rest_str + ext
    return result

def hash_names(f_names, randomize=0):
    '''k danemu seznamu files vyrobi dictionary se starym a novym filename
    serazene nahodne.
    :param f_names name tuple (full path)
    :param randomize switch 0 means randomize, anything else - no change of order
    :return dictionary of old and new file names (full path)'''
    counter = 1
    remaining = list(f_names)
    new_names = {}

    validate_files(remaining)
    directory_path, _ = separate_full_path(remaining[0])

    while len(remaining) > 0:       # samotna funkce zpracovani file name
        if randomize == 0:
            element = random.choice(remaining)
        else:
            element = remaining[counter % len(remaining)]
        _, name = separate_full_path(element)
        name_r = strip_first_alphanumeric(name)
        name_new = directory_path + prepare_counter(counter) + '-' + name_r
        new_names[element] = name_new
        remaining.remove(element)
        counter += 1
    return new_names

def remove_numbers_from_files(f_names):
    ''' Projde dodany list souboru, zvaliduje jejich jmena a vyjme numericke znaky na
    jejich zacatku.
    :param f_names file names tuple (full path)
    :return dictionary of old and new file names (full path)
    '''
    remaining = list(f_names)
    new_names = {}

    validate_files(remaining)
    directory_path, _ = separate_full_path(remaining[0])
    while len(remaining) > 0:
        element = remaining[0]
        _, name = separate_full_path(element)
        name_strip = strip_first_alphanumeric(name)
        name_new = directory_path + name_strip
        new_names[element] = name_new
        remaining.remove(element)
    return new_names


def validate_files(remaining):
    '''Rutina zkontroluje jestli soubor ma priponu a jestli neni v ignorovanych.
    Pozor! Modifikuje dodany list, nic nevraci.'''
    for nam in list(remaining):
        _, n = separate_full_path(nam)
        if n in __IGNORE_NAMES__ or '.' not in n.lstrip('.'):
            remaining.remove(nam)
    print('z toho {} platnych'.format(len(remaining)))


if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else '.'
    files = tree_walker(target, False)
    print('nacteno {} files.'.format(len(files)))
    files = remove_numbers_from_files(files)      # odstrani ciselne prefixy
    mapping = hash_names(list(files.keys()))      # zahashuje soubory podle cisel
    rename_files(mapping)
    print('Done!')



