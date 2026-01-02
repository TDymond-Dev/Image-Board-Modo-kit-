from PySide import QtCore, QtGui

# colors

color_background = QtGui.QColor('#393939')

color_gridLine_dark = QtGui.QColor(50,50,50)

color_griLine_light = QtGui.QColor(70,70,70)

color_green = QtGui.QColor("#555555")

# pens

pen_light = QtGui.QPen(color_griLine_light)
pen_light.setWidth(4)

pen_dark = QtGui.QPen(color_gridLine_dark)
pen_dark.setWidth(7)


# brushes

green_brush = QtGui.QBrush(color_green)


def meshContainerBrush():
    gradient = QtGui.QLinearGradient(0, 0, 100, 100)
    gradient.setColorAt(0, QtGui.QColor(77, 77, 77, 255))
    gradient.setColorAt(1, QtGui.QColor(77, 77, 77, 255))
    brush = QtGui.QBrush(gradient)
    return brush

def meshContainerPen():
    pen = QtGui.QPen()
    pen.setStyle(QtCore.Qt.SolidLine)
    pen.setWidth(1.0)
    pen.setColor(QtGui.QColor(77, 77, 77, 255))
    return pen

def normalTextFont():
    font = QtGui.QFont()
    font.setPixelSize(14)
    font.setBold(True)
    font.setFamily("Calibri")
    return font

def uiTitleFont():
    font = QtGui.QFont()
    font.setPixelSize(25)
    font.setBold(True)
    font.setFamily("Calibri")
    return font

def deleteBrush():
    brush = QtGui.QBrush(QtGui.QColor(255,0,0,255))
    return brush

def deletePen():
    pen = QtGui.QPen(QtGui.QColor(255,0,0,255))
    pen.setWidth(2)
    return pen