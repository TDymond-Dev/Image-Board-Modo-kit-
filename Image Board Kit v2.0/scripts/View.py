#python

from PySide import QtGui, QtCore

import style
import lx, os
import pickle
from os.path import expanduser
from os import listdir
from os.path import isfile, join
import functools, math
import Scene, GraphicItem, style
import modo

class view(QtGui.QGraphicsView):
    def __init__(self ):
        super(view, self).__init__()
        self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
        self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
        self.setInteractive(True)
        size = 50000
        self.setSceneRect(0.0 ,0.0, size, size)
        self.color_mode = False

        self.zoom_count = 0
        self.pan_count = 0

        self.zoomFactor = 1.0
        self.inFactor = 1.2
        self.outFactor = 1 / self.inFactor

        self.setDragMode(QtGui.QGraphicsView.ScrollHandDrag)
        self.setFrameStyle(QtGui.QFrame.NoFrame)

        self.gridSize = 100
        self.gridSquares = 25

        sceneView = Scene.scene()
        self.setScene(sceneView)
        self.setViewCenter()
        self.factor = QtGui.QTransform()
        self.zoomLevel = 1.0
        self.scaleV = 1
        self.scale(0.2,0.2)
        self.tablet_zoom = False
        self.tick_pos = QtCore.QPoint(0,0)

        # self.update()

        self.setTransformationAnchor(QtGui.QGraphicsView.AnchorUnderMouse)
        #self.setTransformationAnchor(QtGui.QGraphicsView.NoAnchor)
       # self.setTransformationAnchor(QtGui.QGraphicsView.ViewportAnchor)
        #self.setViewportUpdateMode(QtGui.QGraphicsView.SmartViewportUpdate)
        self.drag = False
        self.itemDragging = False
        self.setObjectName('View')

        brushB = QtGui.QBrush(QtCore.Qt.SolidPattern)
        brushB.setColor(QtGui.QColor(42, 42, 42, 255))
        self.setBackgroundBrush(brushB)

        self.red = 100
        self.green = 100
        self.blue = 100
        self.lock_state = False

    def wheelEvent(self, event):
       self.zoom(event.delta())

    def zoom(self, delta):
        self.outFactor = 1 / self.inFactor

        if delta > 0:
            self.zoomFactor = self.inFactor
        elif delta < 0:
            self.zoomFactor = self.outFactor

        self.scale(self.zoomFactor, self.zoomFactor)


    def mousePressEvent(self, event):
        print "View Mouse press"
        self.__mousePressPos = None
        self.__mouseMovePos = None

        self.prevPos = event.pos()
        mouse_item = self.scene().itemAt(self.mapToScene(event.pos()))

        if (event.modifiers() & QtCore.Qt.ControlModifier) and (event.modifiers() & QtCore.Qt.ShiftModifier):
            if isinstance(mouse_item, GraphicItem.img):
                lx.eval('clip.addStill "%s"' % mouse_item.path)
                #lx.eval('item.create backdrop')
                scene = modo.Scene()
                name = ""
                print "Begin Bail"
                for item in scene.selectedByType(lx.symbol.sITYPE_VIDEOSTILL):
                    name = item.name

                lx.eval('item.create backdrop')
                lx.out("My Name: %s" % name)
                lx.eval('backdrop.edit {%s:videoStill001}' % name)

                return

        if event.modifiers() == QtCore.Qt.NoModifier:
            print "Mo Modifier Active"
            if event.button() == QtCore.Qt.MiddleButton:
                print "Pan"
                self.drag = True
            if event.button() == QtCore.Qt.LeftButton:
                if isinstance(mouse_item, GraphicItem.img):
                    print "Select Image"
                    super(view, self).mousePressEvent(event)
                else:
                    print "Drag Select"
                    self.setDragMode(QtGui.QGraphicsView.RubberBandDrag)
                    super(view, self).mousePressEvent(event)
            return
        else:

            if isinstance(mouse_item, GraphicItem.img) and event.modifiers() == QtCore.Qt.ShiftModifier or event.modifiers() == QtCore.Qt.AltModifier:
                print "Select Image"
                super(view, self).mousePressEvent(event)

            print "Modifier Active"
            if  event.modifiers() == (QtCore.Qt.ControlModifier | QtCore.Qt.AltModifier):
                print "Modifier Zoom"
                self.tablet_zoom = True
                self.tick_pos = event.pos()
            elif event.modifiers() == (QtCore.Qt.ShiftModifier | QtCore.Qt.AltModifier):
                print "Modifier Pan"
                self.drag = True
            return


        super(view, self).mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        mouse_item = self.scene().itemAt(self.mapToScene(event.pos()))

        if event.modifiers() == QtCore.Qt.ControlModifier:
            self.fitInView(self.scene().itemsBoundingRect(), QtCore.Qt.KeepAspectRatio)
        else:

            self.fitInView(mouse_item, QtCore.Qt.KeepAspectRatio)
            center = self.mapToScene(self.viewport().rect().center())

            delta = center.toPoint() - mouse_item.mapToScene(mouse_item.boundingRect().center()).toPoint()
            mouse_item.setPos(mouse_item.pos().x() + delta.x(), mouse_item.pos().y() + delta.y())

    def mouseMoveEvent(self, event):
        if self.color_mode == True:
            mouse_pos = self.mapToScene(event.pos())
            item = self.scene().itemAt(mouse_pos)
            if isinstance(item, GraphicItem.img):
                image = item.pixmap.toImage()

                lcl_pos = item.mapFromScene(mouse_pos)
                point = QtCore.QPoint(lcl_pos.x(), lcl_pos.y())

                rgb = image.pixel(point)
                self.red = QtGui.qRed(rgb)
                self.green = QtGui.qGreen(rgb)
                self.blue = QtGui.qBlue(rgb)

                self.color = 255
                if self.red > 175 and self.green > 175 and self.blue > 175:
                    self.color = 0

                self.parentWidget().color_frame.setStyleSheet("background-color:rgb(%s,%s,%s)" % (self.red, self.green, self.blue))
                self.parentWidget().red_lbl.setText("Red: %s" % self.red)
                self.parentWidget().red_lbl.setStyleSheet("color:rgb(%s,%s,%s)" % (self.color, self.color, self.color))
                self.parentWidget().green_lbl.setText("Green: %s" % self.green)
                self.parentWidget().green_lbl.setStyleSheet("color:rgb(%s,%s,%s)" % (self.color, self.color, self.color))
                self.parentWidget().blue_lbl.setText("Blue: %s" % self.blue)
                self.parentWidget().blue_lbl.setStyleSheet("color:rgb(%s,%s,%s)" % (self.color, self.color, self.color))

        if self.drag == True:
            self.currentPos = self.mapToParent(event.pos())
            self.mousePos = self.mapToScene(event.pos())
            delta = (self.mapToScene(event.pos()) - self.mapToScene(self.prevPos)) * -1.0
            center = QtCore.QPoint(self.viewport().width() / 2 + delta.x(),
                                   self.viewport().height() / 2 + delta.y())
            newCenter = self.mapToScene(center)
            self.centerOn(newCenter)
            self.prevPos = event.pos()
        elif self.tablet_zoom == True:
            if self.tick_pos.x() > event.pos().x():
                self.zoom(-0.5)
            else:
                self.zoom(0.5)

            self.tick_pos = event.pos()
            print "Doing Tablet Zoom"

        super(view, self).mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self.drag:

            self.drag = False
            self.setCursor(QtCore.Qt.ArrowCursor)

        if self.tablet_zoom == True:
            self.tablet_zoom = False
       # if self.dragMode() == QtGui.QGraphicsView.ScrollHandDrag:

       # else:
            #self.setDragMode(QtGui.QGraphicsView.NoDrag)
        super(view, self).mouseReleaseEvent(event)


    def keyPressEvent(self, event):
        pos = self.mapFromGlobal(QtGui.QCursor.pos())
        if event.key() == QtCore.Qt.Key_A and event.modifiers() == QtCore.Qt.ControlModifier:
            for item in self.scene().items():
                item.setSelected(True)

        if event.key() == QtCore.Qt.Key_E:
            self.color_mode = True


        mouse_item = self.scene().itemAt(self.mapToScene(pos))
        if event.key() == QtCore.Qt.Key_W:
            if isinstance(mouse_item, GraphicItem.img):
                lx.eval('clip.addStill "%s"' % mouse_item.path)
                # lx.eval('item.create backdrop')
                scene = modo.Scene()
                name = ""
                print "Begin Bail"
                for item in scene.selectedByType(lx.symbol.sITYPE_VIDEOSTILL):
                    name = item.name

                lx.eval('item.create backdrop')
                lx.out("My Name: %s" % name)
                lx.eval('backdrop.edit {%s:videoStill001}' % name)

            print "Color Mode Disabled"

    def keyReleaseEvent(self, event):
        self.color_mode = False

    def setViewCenter(self):
        self.centerOn(self.sceneRect().width() / 2, self.sceneRect().height() / 2)

    def dragEnterEvent(self, e):
        e.accept()

    def dragMoveEvent(self, event):
        pass

    def drawBackground(self, painter, rect):
        for item in self.scene().items():
            if isinstance(item, QtGui.QGraphicsLineItem):
                self.scene().deleteItem(item)

        self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.setTransformationAnchor(QtGui.QGraphicsView.AnchorUnderMouse)

        background_brush = QtGui.QBrush(style.color_background, QtCore.Qt.SolidPattern)
        painter.fillRect(rect, background_brush)

        # here we create our grid
        left = int(math.floor(rect.left()))
        right = int(math.ceil(rect.right()))
        top = int(math.floor(rect.top()))
        bottom = int(math.ceil(rect.bottom()))
 
        first_left = left - (left % self.gridSize)
        first_top = top - (top % self.gridSize)

        # compute all lines to be drawn
        lines_light, lines_dark = [], []
        for x in range(first_left, right, self.gridSize):
            if x % (self.gridSize * self.gridSquares) != 0:
                lines_light.append(QtCore.QLine(x, top, x, bottom))
            else:
                lines_dark.append(QtCore.QLine(x, top, x, bottom))

        for y in range(first_top, bottom, self.gridSize):
            if y % (self.gridSize * self.gridSquares) != 0:
                lines_light.append(QtCore.QLine(left, y, right, y))
            else:
                lines_dark.append(QtCore.QLine(left, y, right, y))

        # draw the lines
        painter.setPen(style.pen_light)
        painter.drawLines(lines_light)

        painter.setPen(style.pen_dark)
        painter.drawLines(lines_dark)


    def contextMenuEvent(self, event):
        menu = QtGui.QMenu()

        menu.addAction('Import Image')
        menu.addSeparator()
        self.createBoardMenu(menu)
        menu.addSeparator()
        menu.addAction('Delete Selected')
        menu.addSeparator()
        menu.addAction('Lock/Unlock Board')

        menu.addSeparator()
        menu.addAction('Stack on Top')
        menu.addAction('Stack on Bottom')

        menu.addSeparator()
        menu.addAction('Align All Vertical')
        menu.addAction('Align All Horizontal')

        menu.addSeparator()
        menu.addAction('Align Selected Vertical')
        menu.addAction('Align Selected Horizontal')
        menu.addSeparator()
        menu.addAction('Pack')
        menu.addSeparator()
        menu.addAction('Normalize')
        pos = QtGui.QCursor.pos()
        self.selectedAction = menu.exec_(pos)
        try:
            if self.selectedAction.text() == 'Import Image':
                self.parent().importImage()
            if self.selectedAction.text() == 'Delete Selected':
                self.scene().deleteItem()
            if self.selectedAction.text() == 'Stack on Top':
                item = self.scene().itemAt(self.mapToScene(event.pos()))
                if isinstance(item, GraphicItem.img):

                    self.scene().stackingList.remove(item)
                    self.scene().stackingList.append(item)

                    for image in self.scene().stackingList:
                        index = self.scene().stackingList.index(image)
                        image.setZValue(index)
                        print index
                else:
                    msgBox = QtGui.QMessageBox()
                    msgBox.setWindowTitle("Stacking Error")
                    msgBox.setText("Please make sure you have a image under the mouse before executing")
                    msgBox.exec_()
                    return
            if self.selectedAction.text() == 'Stack on Bottom':
                print "Stacking List Length: %s" % len(self.scene().stackingList)
                item = self.scene().itemAt(self.mapToScene(event.pos()))
                if isinstance(item, GraphicItem.img):

                    self.scene().stackingList.remove(item)
                    self.scene().stackingList.insert(0, item)

                    for image in self.scene().stackingList:
                        index = self.scene().stackingList.index(image)
                        image.setZValue(index)
                        print index
                else:
                    msgBox = QtGui.QMessageBox()
                    msgBox.setWindowTitle("Stacking Error")
                    msgBox.setText("Please make sure you have a image under the mouse before executing")
                    msgBox.exec_()
                    return

        except Exception, e:
            print e

        if self.selectedAction.text() == 'Align All Vertical':
            self.alignAll("vertical", False)
        if self.selectedAction.text() == 'Align All Horizontal':
            self.alignAll("horizontal", False)

        if self.selectedAction.text() == 'Align Selected Vertical':
            self.alignAll("vertical", True)
        if self.selectedAction.text() == 'Align Selected Horizontal':
            self.alignAll("horizontal", True)
        if self.selectedAction.text() == 'Pack':
            self.packImages()
        if self.selectedAction.text() == 'Normalize':
            self.Normalize()
        if self.selectedAction.text() == 'Lock/Unlock Board':
            self.ChangeLockState()

    def ChangeLockState(self):
        if self.lock_state == False:
            for item in self.scene().items():
                item.setEnabled(False)
                self.lock_state = True
            self.parentWidget().setStyleSheet("QWidget {background-color: yellow}")
        else:
            for item in self.scene().items():
                item.setEnabled(True)
                self.lock_state = False
            self.parentWidget().setStyleSheet("QWidget {background-color: rgb(77,77,77}")

    def SortHeight(self, val):
        return val[2]



    def setup_images(self, sortby, filter_by_selection):
        item_list = []

        for item in self.scene().items():
            if isinstance(item, GraphicItem.img):
                if filter_by_selection == True:
                    if item.isSelected() == True:
                        item_struct = []
                        item_struct.append(item)
                        item_struct.append(item.rect.width())
                        item_struct.append(item.rect.height())
                        item_struct.append(item.rect.center())
                        item_struct.append(item.rect.topLeft())
                        item_struct.append(item.rect.topRight())
                        item_struct.append(item.rect.width() * item.rect.height())
                        item_list.append(item_struct)
                else:
                    item_struct = []
                    item_struct.append(item)
                    item_struct.append(item.rect.width())
                    item_struct.append(item.rect.height())
                    item_struct.append(item.rect.center())
                    item_struct.append(item.rect.topLeft())
                    item_struct.append(item.rect.topRight())
                    item_struct.append(item.rect.width() * item.rect.height())
                    item_list.append(item_struct)

        if sortby == "width":
            sorted(item_list, key=lambda x: x[1])
        elif sortby == "height":
            sorted(item_list, key=lambda x: x[2], reverse = True)
        elif sortby == "center":
            sorted(item_list, key=lambda x: x[3])
        elif sortby == "topLeft":
            sorted(item_list, key=lambda x: x[4])
        elif sortby == "topRight":
            sorted(item_list, key=lambda x: x[5])
        elif sortby == "area":
            sorted(item_list, key=lambda x: x[6])

        return item_list

    def alignAll(self, mode, filter_by_selection):
        mouse_pos = self.mapToScene(self.viewport().rect().center())

        if (mode == "horizontal"):
            item_list = self.setup_images("width", filter_by_selection)

            going_left = []
            going_right = []
            for i in range(0, len(item_list)):
                if i % 2 == 0:
                    going_left.append(item_list[i])
                else:
                    going_right.append(item_list[i])

            going_right_pos = mouse_pos
            for item in going_right:
                item[0].setPos(going_right_pos)
                going_right_pos = QtCore.QPoint(going_right_pos.x() + item[1], going_right_pos.y())
                print going_right_pos

            going_left_pos = mouse_pos
            for item in going_left:
                going_left_pos = QtCore.QPoint(going_left_pos.x() - item[1], going_left_pos.y())
                item[0].setPos(going_left_pos)
        else:
            item_list = self.setup_images("height", filter_by_selection)

            going_up = []
            going_down = []
            for i in range(0, len(item_list)):
                if i % 2 == 0:
                    going_up.append(item_list[i])
                else:
                    going_down.append(item_list[i])

            height = mouse_pos.y()
            for item in going_down:
                width = mouse_pos.x() - (item[1] / 2)
                point = QtCore.QPoint(width, height)
                item[0].setPos(point)
                height += item[2]

            going_up_pos = mouse_pos
            for item in going_up:
                going_up_pos = QtCore.QPoint(mouse_pos.x() - (item[1] / 2), going_up_pos.y() - item[2])
                item[0].setPos(going_up_pos)

    def packImages(self):
        # Create a list of boxes
        print "Packing Images"

        item_list = self.setup_images("height", False)
        n = len(item_list)
        for i in range(n):
            for j in range(0, n - i - 1):
                if item_list[j][2] < item_list[j + 1][2]:
                    item_list[j], item_list[j + 1] = item_list[j + 1], item_list[j]

        total_area = 0.0
        for item in item_list:
            total_area += item[1] * item[2]

        sq = math.sqrt(total_area)
        #print "%s ~~ %s" %(sq, total_area)
        row_list = []
        new_row = []
        track_width = 0.0
        for item in item_list:

            new_row.append(item)
            #print len(new_row)
            track_width += item[1]
            # if we reach over the maximum row width
            if track_width > sq or item == item_list[-1]:
                #print ("Starting new row")
                row_list.append(new_row)
                track_width = 0.0
                new_row = []

        mouse_pos = self.mapToScene(self.viewport().rect().center())
        #print mouse_pos
        x_pos = 0.0
        y_pos = 0.0
        #print "Number of rows: %s" % len(row_list)
        for row in row_list:
            for item in row:
                item[0].setPos(mouse_pos.x() + x_pos, mouse_pos.y() + y_pos)
                x_pos += item[1]
            x_pos = 0.0
            y_pos += row[0][2]

        for item in item_list:
            item[0].setPos(item[0].pos().x() - (sq / 2), item[0].pos().y() - (sq / 2) )

    def Normalize(self):
        item_list = self.setup_images("area", False)

        total_width = 0.0
        total_height = 0.0
        for item in item_list:
            total_width += item[1]
            total_height += item[2]

        avg_width = total_width / len(item_list)
        avg_height = total_height / len(item_list)

        for item in item_list:
            print "~~~~~~~~~~~~~~~~~~~~~~~~~"
            print item[0].rect.width()
            item[0].resize(avg_width, avg_height)
            print item[0].rect.width()

    def get_scroll_state(self):
        centerPoint = self.mapToScene(self.rect().center())

        scale_amount = self.transform().m11()

        viewPos = [centerPoint.x(), centerPoint.y(), scale_amount]
        return viewPos

    def set_scroll_state(self, scroll_state):
        self.centerOn(scroll_state[0], scroll_state[1])

        transform = QtGui.QTransform(scroll_state[2], 0.0, 0.0, 0.0, scroll_state[2], 0.0, 0.0, 0.0, 1.0)
        self.setTransform(transform)

    def createBoardMenu(self, menu):

        # Setup menu bar

        self.menuBar = QtGui.QMenuBar(self)
        self.menuBar.setContentsMargins(0, 0, 0, 0)
        self.menuBar.setFixedHeight(20)

        self.file_menu = self.menuBar.addMenu('&Board')
        menu.addMenu(self.file_menu)

        manual = QtGui.QAction("Manual", self)
        manual.triggered.connect(self.parentWidget().openPrefWindow)
        self.manual = self.menuBar.addAction(manual)

        # Add Actions to file menu

        self.file_menu.addAction('&Clear Board', self.parentWidget().new)

        self.file_menu.addSeparator()

        saveBoard = QtGui.QAction("&Save Board", self)

        saveBoard.setStatusTip("Save Board")
        saveBoard.triggered.connect(self.parentWidget().save)
        self.file_menu.addAction(saveBoard)

        self.file_menu.addSeparator()

        loadBoard = QtGui.QAction("&Load Board", self)

        loadBoard.setStatusTip("Load Board")
        loadBoard.triggered.connect(self.parentWidget().loadBoard)
        self.file_menu.addAction(loadBoard)

        self.add_common_loads()

        self.file_menu.addSeparator()

        manual = QtGui.QAction("Manual", self)
        manual.triggered.connect(self.parentWidget().openPrefWindow)
        self.manual = self.file_menu.addAction(manual)

    def add_common_loads(self):
        load_menu = self.file_menu.addMenu('&Load Common')

        onlyfiles = [f for f in listdir(self.parentWidget().directory) if isfile(join(self.parentWidget().directory, f))]
        for file in onlyfiles:
            if ".moBoard" in file:
                load_action = QtGui.QAction("&%s" % file, self)
                load_menu.addAction(load_action)
                load_action.triggered.connect(functools.partial(self.parentWidget().load_action, file))
