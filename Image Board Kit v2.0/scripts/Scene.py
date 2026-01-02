#python

import View, GraphicItem
from PySide import QtGui, QtCore



class scene(QtGui.QGraphicsScene):
    def __init__(self):
        super(scene, self).__init__()

        self.nodeList = []
        self.stackingList = []

        self.scene_width, self.scene_height = 50000, 50000
        self.setSceneRect(self.scene_width // 2, self.scene_height // 2, self.scene_width, self.scene_height)

        self.selectedGroup = GraphicItem.group()
        self.selectedGroup.setZValue(self.noOfItems() + 1)

        self.addItem(self.selectedGroup)

        self.gridSize = 20
        self.gridSquares = 5
        print "Created Scene"

    def noOfItems(self):
        count = 0
        for item in self.items():
            count += 1

        return count

    def itemAtPoint(self,pos):
        return self.itemAt(pos)

    def addImage(self,name):
        image = GraphicItem.img(name)
        self.addItem(image)

        view = self.views()[0]

        center = QtCore.QPoint(view.viewport().width() / 2, view.viewport().height() / 2)
        newCenter = view.mapToScene(center)
        x = newCenter.x() - (image.boundingRect().width() / 2)
        y = newCenter.y() - (image.boundingRect().height() / 2)


        print "Adding image at pos: %s_%s" %(x, y)
        image.setPos(x, y)
        self.stackingList.append(image)
        index = self.stackingList.index(image)
        image.setZValue(index)

        view.packImages()


        if image.scene().views()[0].lock_state == True:
            image.setEnabled(False)



    def mousePressEvent(self, event):
        print "Pressed Scene"


        pos = self.views()[0].mapFromGlobal(QtGui.QCursor.pos())
        print pos
        posI = self.views()[0].mapToScene(pos)
        print posI
        image = self.itemAt(posI)
        if isinstance(image, GraphicItem.img) and event.modifiers() == (QtCore.Qt.ShiftModifier | QtCore.Qt.AltModifier):
            print "Shift Alt clicked on image - scene event"
            return
        if isinstance(image, GraphicItem.img) and event.modifiers() == (QtCore.Qt.ControlModifier | QtCore.Qt.AltModifier):
            print "Control Alt clicked on image - scene event"
            return


        super(scene, self).mousePressEvent(event)

    def deleteItem(self):
        for item in self.items():
            if item.isSelected() == True:
                self.removeItem(item)

        self.update()

    def addToSelectedGroup(self, item):
        self.selectedGroup.addToGroup(item)
        self.selectedGroup.setSelected(True)







