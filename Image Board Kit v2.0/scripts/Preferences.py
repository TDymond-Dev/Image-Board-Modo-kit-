#python

import style

from PySide import QtGui, QtCore
#import lx
import os
import pickle
from os.path import expanduser
from os import listdir
from os.path import isfile, join
import functools, math
import Scene, View, GraphicItem, sys

class preferencesWindow(QtGui.QDialog):
    def __init__(self, parent):
        super(preferencesWindow, self).__init__(parent)

        self.setWindowTitle("Instruction Manual")

        layout = QtGui.QVBoxLayout()
        layout.setAlignment(QtCore.Qt.AlignTop)
        lbl = QtGui.QLabel("Middle Mouse Click - Pan Viewport")
        lbl_a = QtGui.QLabel("Middle Mouse Scroll - Zoom Viewport")
        lbl_b = QtGui.QLabel("Left Click Image - Select")
        lbl_c = QtGui.QLabel("Left Click + Drag Image - Move Image")
        lbl_d = QtGui.QLabel("Left Click Off Image and Drag - Select Multiple Images")
        lbl_e = QtGui.QLabel("Double Left Click Image - Center and fit Image in view")
        lbl_f = QtGui.QLabel("Right Click Viewport - Bring Up Option Menu")
        lbl_6 = QtGui.QLabel("Ctrl + A - Select all images")
        lbl_g = QtGui.QLabel("      Menu Option: Import Image - Import Image into Scene.")
        lbl_1 = QtGui.QLabel("          Board Menu Option: Clear Board - Remove all images from the board")
        lbl_2 = QtGui.QLabel("          Board Menu Option: Save Board - Save the current board to a file")
        lbl_3 = QtGui.QLabel("          Board Menu Option: Load Board - Load Board from a file")
        lbl_4 = QtGui.QLabel("          Board Menu Option: Load Common - Displays all boards saved in the default folder")
        lbl_5 = QtGui.QLabel("          Board Menu Option: Manual - Displays instructions on how to use all ")
        lbl_h = QtGui.QLabel("      Menu Option: Delete Selected Images - Remove selected images from the board.")
        lbl_i = QtGui.QLabel("      Menu Option: Stack on Bottom - Bring Image to the front.")
        lbl_j = QtGui.QLabel("      Menu Option: Stack on Top - Send Image to the back.")
        lbl_k = QtGui.QLabel("      Menu Option: Align All - Align all images on the board from top to bottom or left to right.")
        lbl_l = QtGui.QLabel("      Menu Option: Align Selected - Align selected images on the board from top to bottom or left to right.")
        lbl_o = QtGui.QLabel("      Menu Option: Pack - Packs all images in the scene into a optimized space.")
        lbl_m = QtGui.QLabel("      Menu Option: Normalize - Roughly makes all images of the same size.")
        lbl_7 = QtGui.QLabel("Hold down E over Image - Picks the color of the image pixel directly under the mouse, release to stop")
        lbl_8 = QtGui.QLabel("Left Click on color bar at bottom - Adds current selected color to swatch kit swatch folder, add a path in color picker to see colors")
        lbl_9 = QtGui.QLabel("Shift + Lmb and drag left to right to scale image")
        lbl_10 = QtGui.QLabel("Alt + Lmb and drag around center of image to rotate")

        layout.addWidget(lbl)
        layout.addWidget(lbl_a)
        layout.addWidget(lbl_b)
        layout.addWidget(lbl_c)
        layout.addWidget(lbl_d)
        layout.addWidget(lbl_e)
        layout.addWidget(lbl_f)
        layout.addWidget(lbl_6)
        layout.addWidget(lbl_g)
        layout.addWidget(lbl_1)
        layout.addWidget(lbl_2)
        layout.addWidget(lbl_3)
        layout.addWidget(lbl_4)
        layout.addWidget(lbl_5)

        layout.addWidget(lbl_h)
        layout.addWidget(lbl_i)
        layout.addWidget(lbl_j)
        layout.addWidget(lbl_k)
        layout.addWidget(lbl_l)
        layout.addWidget(lbl_o)
        layout.addWidget(lbl_m)

        layout.addWidget(lbl_7)
        layout.addWidget(lbl_8)
        layout.addWidget(lbl_9)
        layout.addWidget(lbl_10)

        layout.setAlignment(QtCore.Qt.AlignHCenter)
        self.setLayout(layout)


    def closeEvent(self, event):
        print "Closing Prefernces window"