# python

from PySide import QtGui, QtCore

import style
import lx
import os
import pickle
from os.path import expanduser
from os import listdir
from os.path import isfile, join
import functools, math
import Scene, View, GraphicItem, sys, Preferences

class color_frame(QtGui.QFrame):
    def __init__(self):
        super(color_frame, self).__init__()
        self.setStyleSheet("background-color:rgb(100,100,100)")
        self.setFixedHeight(30)

    def mousePressEvent(self, event):
        lx.out("Add Color")
        self.add_color()

    def add_color(self):

        red = round(self.parentWidget().view.red / 255.0, 3)
        green = round(self.parentWidget().view.green / 255.0, 3)
        blue = round(self.parentWidget().view.blue / 255.0, 3)

        lx.eval("color.presetSave {%s/swatch_colors/color_%s_%s_%s.lxc} {%s %s %s}" % (self.parentWidget().home, red, green, blue, red, green, blue))

class nodeWindow(QtGui.QFrame):
    def __init__(self):
        super(nodeWindow, self).__init__()
        #self.setGeometry(100,100,2000,1600)
        # Variables


        palette = QtGui.QPalette()
        palette.setColor(QtGui.QPalette.Background, QtCore.Qt.black)
       # self.autoFillBackground(True)
        self.setPalette(palette)


        self.view = View.view()
        self.view.setParent(self)

        self.color_frame = color_frame()
        self.color_frame.setParent(self)

        self.color_frame_layout = QtGui.QHBoxLayout()
        self.color_frame_layout.setAlignment(QtCore.Qt.AlignHCenter)

        self.color_frame.setLayout(self.color_frame_layout)

        self.red_lbl = QtGui.QLabel("Red: 100")
        self.green_lbl = QtGui.QLabel("Blue: 100")
        self.blue_lbl = QtGui.QLabel("Green: 100")
        self.color_frame_layout.addWidget(self.red_lbl)
        self.color_frame_layout.addWidget(self.green_lbl)
        self.color_frame_layout.addWidget(self.blue_lbl)



        # Initial Setup

        #self.window_frame = QtGui.QFrame()
        self.window_frame_layout = QtGui.QVBoxLayout()
        self.window_frame_layout.setSpacing(0)
        self.window_frame_layout.setContentsMargins(1, 1, 1, 1)

        #self.window_frame.setLayout(self.window_frame_layout)

        # View
        self.setLayout(self.window_frame_layout)

        self.window_frame_layout.addWidget(self.view)
        self.window_frame_layout.addWidget(self.color_frame)

        # Window

        #self.setCentralWidget(self.window_frame)

        self.tablet_state = False
        self.zoom_sense = 4.0
        self.pan_sense = 4.0

        self.home = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        print "home:%s" % self.home
        self.directory = r'%s/save_files' % self.home
        print "Directory: %s" % self.directory


        self.import_path = lx.eval("user.value ib_default_import_path ?")

        if self.import_path == "":
            lx.eval("user.value ib_default_import_path {%s}" % self.directory)
        else:
            print "Path is set"

        self.defaultFilePath = ""


        #self.createFileBar()

    def addColor(self):
        lx.out("Added a Color")

    def resizeEvent(self, event):
        pass
        #self.menuBar.setGeometry(0, 0, self.width(), 30)

    def createFileBar(self):

        #Setup menu bar

        self.menuBar = QtGui.QMenuBar(self)
        self.menuBar.setContentsMargins(0,0,0,0)
        self.menuBar.setFixedHeight(20)
        #self.menuBar.setGeometry(0,0,self.width(), )

        self.file_menu = self.menuBar.addMenu('&File')

        manual = QtGui.QAction("Manual", self)
        manual.triggered.connect(self.openPrefWindow)
        self.manual = self.menuBar.addAction(manual)

        # Add Actions to file menu

        self.file_menu.addAction('&Clear Board', self.new)

        importImage = QtGui.QAction("&Import Image", self)

        importImage.setStatusTip("Import Image")
        importImage.triggered.connect(self.importImage)
        self.file_menu.addAction(importImage)

        self.file_menu.addSeparator()

        saveBoard = QtGui.QAction("&Save Board", self)
        # saveBoard.setShortcut("Ctrl+S")
        saveBoard.setStatusTip("Save Board")
        saveBoard.triggered.connect(self.save)
        self.file_menu.addAction(saveBoard)

        self.file_menu.addSeparator()

        loadBoard = QtGui.QAction("&Load Board", self)
        # loadBoard.setShortcut("Ctrl+O")
        loadBoard.setStatusTip("Load Board")
        loadBoard.triggered.connect(self.loadBoard)
        self.file_menu.addAction(loadBoard)

        self.add_common_loads()

    def add_common_loads(self):
        load_menu = self.file_menu.addMenu('&Load Common')

        onlyfiles = [f for f in listdir(self.directory) if isfile(join(self.directory, f))]
        for file in onlyfiles:
            if ".moBoard" in file:
                load_action = QtGui.QAction("&%s" % file, self)
                load_menu.addAction(load_action)
                load_action.triggered.connect(functools.partial(self.load_action, file))


    def load_action(self, file):
        print "Filename: %s" % file
        loadCount = 0
        try:

            print self.directory
            fileName = "%s\%s" % (self.directory, file)
            with open(fileName, 'rb') as f:
                if loadCount == 0:
                    self.new()
                try:
                    temp = pickle.load(f)
                    self.deserialise(temp)
                except:
                    pass
                loadCount += 1
        except Exception as e:
            print e

    def openPrefWindow(self):
        pos = QtGui.QCursor.pos()

        pref_window = Preferences.preferencesWindow(self)
        pref_window.setGeometry(pos.x(), pos.y(), 500, 300)

        pref_window.show()

    def clearBoard(self):
        for item in self.view.scene().items():
            if isinstance(item, GraphicItem.img):
                self.view.scene().removeItem(item)


    def new(self):
        self.view.scene().stackingList = []
        self.clearBoard()

    def importImage(self):
        temp_path = lx.eval("user.value ib_default_import_path ?")
        #temp_path = self.directory
        names = QtGui.QFileDialog.getOpenFileNames(self, 'Open File', temp_path,
                                                   'Images (*.png *.xpm *.jpg *.tiff *.bmp *.tga *.psd *.eps)')

        print os.path.dirname(os.path.abspath(names[0][0]))
        #print names[0]
        for name in names[0]:
            self.view.scene().addImage(name)

        lx.eval("user.value ib_default_import_path {%s}" % names[0][0])

        #self.scene.items()[0].setFocus()

    def loadBoard(self):
        names = QtGui.QFileDialog.getOpenFileName(self, 'Open File', self.directory, "moImage Files (*.moBoard)")

        if names[0] == "":
            return

        self.clearBoard()
        fileName = names[0]
        with open(fileName, 'rb') as f:
            temp = pickle.load(f)
            self.deserialise(temp)

    def save(self):
        item_count = 0
        for item in self.view.scene().items():
            item_count += 1

        if item_count == 0:
            msgBox = QtGui.QMessageBox()
            msgBox.setWindowTitle("Save Error")
            msgBox.setText("No images in scene, aborting save.")
            msgBox.exec_()
            return

        names = QtGui.QFileDialog.getSaveFileName(self, 'Save File', self.directory, "moImage Files (*.moBoard)")

        if names[0] == "":
            return

        file = "%s" % names[0]
        list = self.serialise()
        with open(file, 'wb') as file:
            pickle.dump(list, file)

        name = os.path.basename(names[0])
        for action in self.view.file_menu.actions():
            if action.text() == "&Load Common":
                load_action = QtGui.QAction("&%s" % name, self)
                action.menu().addAction(load_action)
                load_action.triggered.connect(functools.partial(self.load_action, name))


    def serialise(self):
        imageList = []
        imageList.append(self.view.get_scroll_state())
        for image in self.view.scene().items():

            if isinstance(image, GraphicItem.img):
                print len(imageList)
                imageList.append(image.path)
                imageList.append(image.pos().toPoint())
                imageList.append(image.rotation())
                imageList.append(image.scale())
                imageList.append(image.rect.width())
                imageList.append(image.rect.height())

        if self.view.transform().m11() != 1.0:
            print "Transform is not 1.0"
            print "%s" % self.view.transform().m11()
            print type(self.view.transform().m11())


        return imageList

    def deserialise(self, imageList):
        for index, path in enumerate(imageList):
            print index
            print path
            self.temp_value = imageList[0]
            if index == 0:
                print "Position %s_%s" % (imageList[0][0], imageList[0][1])

            # self.view.scale(imageList[0][2], imageList[0][2])
            if index % 6 == 1:
                image = GraphicItem.img(path)
                image.setTransformOriginPoint(image.boundingRect().center())
                self.view.scene().addItem(image)
                image.setPos(imageList[index + 1])
                image.setRotation(imageList[index + 2])
                print imageList[index + 3]
                image.setScale(imageList[index + 3])
                image.resize(imageList[index + 4], imageList[index + 5])

                self.view.scene().stackingList.append(image)
                index = self.view.scene().stackingList.index(image)
                image.setZValue(index)

            self.view.set_scroll_state(imageList[0])


    def closeEvent(self, event):
        pass
        #lx.eval("user.value ib_default_file {%s}") % self.pref_window.edit_field.text()


def main():
    app = QtGui.QApplication(sys.argv)
    ex = nodeWindow()
    ex.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()




