#python

from PySide import QtGui, QtCore

import style
#import lx, os
import pickle
from os.path import expanduser
from os import listdir
from os.path import isfile, join
import functools, math
import Scene, window, View

class pack_rect():
	def __init__(self, item, height):
		self.item = item
		self.height = height

class group(QtGui.QGraphicsItemGroup):
    def __init__(self):
        super(group, self).__init__()
        self.setFlag(QtGui.QGraphicsItemGroup.ItemIsSelectable)
        self.setFlag(QtGui.QGraphicsItemGroup.ItemIsMovable)
        self.setFlag(QtGui.QGraphicsItemGroup.ItemIsFocusable)


class outline(QtGui.QGraphicsItem):
    def __init__(self,rect):
        super(outline, self).__init__()
        self.rect = rect
        self.setPos(rect.topLeft())

    def shape(self):
        path = QtGui.QPainterPath()
        path.addRect(self.boundingRect())
        return path

    def boundingRect(self):
        return QtCore.QRectF(self.rect)

    def paint(self, painter, option, widget):
        self.pen = QtGui.QPen()
        self.pen.setStyle(QtCore.Qt.SolidLine)
        self.pen.setWidth(5)
        self.pen.setColor(QtGui.QColor(255, 255, 255, 255))
        painter.setPen(self.pen)
        painter.drawRoundedRect(self.boundingRect(), 10, 10)




class img(QtGui.QGraphicsItem):
    def __init__(self, name):
        super(img, self).__init__()
        self.setFlag(QtGui.QGraphicsItem.ItemIsMovable)
        self.setFlag(QtGui.QGraphicsItem.ItemIsSelectable)
        self.setFlag(QtGui.QGraphicsItem.ItemIsFocusable)

        self.factor_scale = 1.0
        self.track_pos = QtCore.QPoint()
        self.move_axis = 0

        self.path = name

        self.pixmap = QtGui.QPixmap(name)
        self.originalPixmap = QtGui.QPixmap(name)

        self.rect = QtCore.QRect(0, 0, self.originalPixmap.width(), self.originalPixmap.height())

        self.brush = QtGui.QBrush(self.originalPixmap)



    def shape(self):
        path = QtGui.QPainterPath()
        path.addRect(self.boundingRect())
        return path

    def boundingRect(self):
        return QtCore.QRectF(self.rect)

    def paint(self, painter, option, widget):
        view = self.scene().views()[0]

        thickness = (view.transform().m11() * 10) + 4
        if thickness > 15:
            thickness = 15

        #print thickness
        #print thickness
        # Pen.
        self.pen = QtGui.QPen()
        self.pen.setStyle(QtCore.Qt.SolidLine)
        self.pen.setWidth(thickness)
        self.pen.setColor(QtGui.QColor(77, 77, 77, 255))

        self.selPen = QtGui.QPen()
        self.selPen.setStyle(QtCore.Qt.SolidLine)
        self.selPen.setWidth(thickness)
        self.selPen.setColor(QtGui.QColor(255, 230, 0, 255))

        painter.setBrush(self.brush)

        if self.isSelected():
            painter.setPen(self.selPen)
        else:
            painter.setPen(self.pen)

        painter.drawRoundedRect(self.boundingRect(), 10, 10)

    def drawFocusRect(self, painter):
        self.focusbrush = QtGui.QBrush()
        self.focuspen = QtGui.QPen(QtCore.Qt.DotLine)
        self.focuspen.setColor(QtCore.Qt.black)
        self.focuspen.setWidthF(20)
        painter.setBrush(self.focusbrush)
        painter.setPen(self.focuspen)
        painter.drawRect(self.focusrect)

    def resize(self, x, y):
        size = QtCore.QSize(x, y)
        pixmap = self.originalPixmap.scaled(size, QtCore.Qt.KeepAspectRatio, QtCore.Qt.FastTransformation)
        print "Pixmap Width: %s" % pixmap.width()
        self.rect = QtCore.QRect(0, 0, pixmap.width(), pixmap.height())
        self.brush = QtGui.QBrush(pixmap)

        self.pixmap = pixmap


    def rotate(self, direction):
        self.setTransformOriginPoint(self.boundingRect().center())

        rotation = self.rotation()
        if direction == "clockwise":
            self.setRotation(rotation + 90.0)
        elif direction == "anticlockwise":
            self.setRotation(rotation - 90.0)

    def mousePressEvent(self, event):
        print "Img click event"
        #if event.modifiers() == QtCore.Qt.ControlModifier:
            #self.defineMoveAxis(event)

        #if event.button() == QtCore.Qt.LeftButton:
            #print "Selected - Image press Event"
            #self.setSelected(True)
            #self.scene().addToSelectedGroup(self)

        super(img, self).mousePressEvent(event)

    def defineMoveAxis(self, event):
        click_pos = self.mapToScene(event.pos())
        print "Click Pos: %s" % self.mapToScene(click_pos)
        top_center = self.mapToScene((self.rect.topRight() + self.rect.topLeft()) / 2)
        left_center = self.mapToScene((self.rect.topLeft() + self.rect.bottomLeft()) / 2)
        right_center = self.mapToScene((self.rect.topRight() + self.rect.bottomRight()) / 2)
        bottom_center = self.mapToScene((self.rect.bottomRight() + self.rect.bottomLeft()) / 2)

        dist_list = []
        dist_top = math.hypot(click_pos.x() - top_center.x(), click_pos.y() - top_center.y())
        dist_list.append(dist_top)
        dist_left = math.hypot(click_pos.x() - left_center.x(), click_pos.y() - left_center.y())
        dist_list.append(dist_left)
        dist_right = math.hypot(click_pos.x() - right_center.x(), click_pos.y() - right_center.y())
        dist_list.append(dist_right)
        dist_bottom = math.hypot(click_pos.x() - bottom_center.x(), click_pos.y() - bottom_center.y())
        dist_list.append(dist_bottom)

        for dist in dist_list:
            print dist

        if dist_list.index(min(dist_list)) == 0 or dist_list.index(min(dist_list)) == 3:
            self.move_axis = 1
        elif dist_list.index(min(dist_list)) == 1 or dist_list.index(min(dist_list)) == 2:
            self.move_axis = 0

        if self.move_axis == 0:
            print "Move in x"
        else:
            print "Move in y"

    def mouseMoveEvent(self, event):
        if event.modifiers() == QtCore.Qt.ShiftModifier and self.scene().views()[0].drag == False:
            self.drag_scale(event)
            return True
        elif event.modifiers() == QtCore.Qt.AltModifier and self.scene().views()[0].drag == False:
            self.drag_rotate(event)
            return True
        elif event.modifiers() == QtCore.Qt.ControlModifier and self.scene().views()[0].drag == False:
            self.drag_move(event)
            return True
        else:
            super(img, self).mouseMoveEvent(event)


    def mouseDoubleClickEvent(self, event):

        if event.modifiers() == QtCore.Qt.ControlModifier:
            self.scene().views()[0].fitInView( self.scene().itemsBoundingRect(), QtCore.Qt.KeepAspectRatio )
        else:

            view = self.scene().views()[0]
            view.fitInView(self, QtCore.Qt.KeepAspectRatio)
            center = view.mapToScene(view.viewport().rect().center())

            delta = center.toPoint() - self.mapToScene(self.boundingRect().center()).toPoint()
            self.setPos(self.pos().x() + delta.x(), self.pos().y() + delta.y())

    def dragMoveEvent(self, event):
        print ("Dragging")

    def sceneEvent(self, event):
        self.update()
        self.scene().update()

        super(img, self).sceneEvent(event)

    def drag_scale(self, event):
        self.setSelected(False)
        if event.pos().x() > self.track_pos.x():
            self.factor_scale += 0.05
            width = self.sceneBoundingRect().width() * 1.05
            height = self.sceneBoundingRect().height() * 1.05
        if event.pos().x() < self.track_pos.x():
            self.factor_scale -= 0.05
            width = self.sceneBoundingRect().width() * 0.95
            height = self.sceneBoundingRect().height() * 0.95

        self.resize(width, height)

        self.track_pos = event.pos()

    def drag_rotate(self, event):
        img_center = self.mapToScene(self.boundingRect().center())
        click_pos = self.mapToScene(event.pos())
        radians = math.atan2(img_center.y() - click_pos.y(), img_center.x() - click_pos.x())
        deg = int(math.degrees(radians))

        self.setTransformOriginPoint(self.rect.center())
        r = range(120, 180)
        if deg in r:
            print "in Range 120 180"
            self.setRotation(60)
        r = range(-180, -120)
        if deg in r:
            self.setRotation(120)
        r = range(-120, -60)
        if deg in r:
            self.setRotation(180)
        r = range(-60, 0)
        if deg in r:
            self.setRotation(240)
        r = range(0, 60)
        if deg in r:
            self.setRotation(300)
        r = range(60, 120)
        if deg in r:
            self.setRotation(360)

    def drag_move(self, event):
        pass
        '''
        transnalte_amount = 100
        if self.move_axis == 0:
            if event.pos().x() > self.track_pos.x():
                self.translate(transnalte_amount, 0)
            if event.pos().x() < self.track_pos.x():
                self.translate(-transnalte_amount, 0)
        elif self.move_axis == 1:
            if event.pos().y() > self.track_pos.y():
                self.translate(0, transnalte_amount)
            if event.pos().y() <= self.track_pos.y():
                self.translate(0, -transnalte_amount)
        self.track_pos = event.pos()
        '''


