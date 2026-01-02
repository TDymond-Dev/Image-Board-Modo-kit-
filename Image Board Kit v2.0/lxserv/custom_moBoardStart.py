#python

import lxifc, modo, lx
import sys, os
from site import addsitedir
import os
import lx
import lxifc
import lxu.command
import modo.dialogs

from PySide import QtGui, QtCore

from site import addsitedir

lx.out("My Test")

import os 
cwd = os.path.dirname(os.path.realpath(__file__))
lx.out("CWD: %s" % cwd)
sitedirNative = r"%s\kit_moBoard\scripts" % cwd

try:
    addsitedir(sitedirNative)
except:
    sys.exit(0)

import window



class windowState(object):
    basicWindowList = {}

    def __init__(self, basicWindow):
        self.__state = None
        self.__editor = basicWindow

    @classmethod
    def add(cls, custpane, basicWindow):
        id = custpane.GetIdentifier()
        cls.basicWindowList[id] = windowState(basicWindow)

    @classmethod
    def load(cls, custpane, basicWindow):
        id = custpane.GetIdentifier()
        state = cls.basicWindowList.get(id)
        if state != None:
            basicWindow.deserialise(state.__state)
            lx.out('deserialise Image Board server')

    @classmethod
    def save(cls, custpane):
        id = custpane.GetIdentifier()
        state = cls.basicWindowList.get(id)
        state.__state = state.__editor.serialise()
        lx.out('Contents of the Image Board has been saved')

class lxBasicWindowServer(lxifc.CustomView):

    def customview_Init(self, pane):

        if pane == None:
            return False

        custPane = lx.object.CustomPane(pane)

        if custPane.test() == False:
            return False

        # get the parent object
        parent = custPane.GetParent()

        # convert to PySide QWidget
        p = lx.getQWidget(parent)

        # Check that it suceeds
        if p != None:

            basicWindow = window.nodeWindow()

            windowState.load(custPane, basicWindow)
            # add our stored windowBasic object
            windowState.add(custPane, basicWindow)
            # if our basicWindow object is not already created.
            if not hasattr(lx, "current_basicWindow"):
                # Store a copy of our basicWindow object to lx for comparison
                lx.current_basicWindow = basicWindow

            layout = QtGui.QVBoxLayout()
            layout.addWidget(basicWindow)
            layout.setContentsMargins(0, 0, 0, 0)
            p.setLayout(layout)
            
            

            return True
            
            

        return False

    def customview_StoreState(self, pane):
        custpane = lx.object.CustomPane(pane)
        windowState.save(custpane)

    def customview_Cleanup(self, pane):
        self.customview_StoreState(pane)
        if hasattr(lx, "current_basicWindow"):
            del (lx.current_basicWindow)

reload(window)

if (not lx.service.Platform().IsHeadless()):
    lx.bless(lxBasicWindowServer, "Image Board")
  