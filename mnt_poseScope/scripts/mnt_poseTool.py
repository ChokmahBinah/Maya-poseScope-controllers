import ctypes
import maya.mel as mel
import maya.cmds as cmds
import maya.api.OpenMaya as OpenMaya
import maya.api.OpenMayaUI as OpenMayaUI
import maya.api.OpenMayaAnim as OpenMayaAnim
import maya.api.OpenMayaRender as OpenMayaRender

import mnt_vpIconbar as vpIconBar

def maya_useNewAPI():
 pass

class CallbackHandler(object):

    def __init__(self, cb, fn):
        self.callback = cb
        self.function  = fn
        self.id = None

    def install(self):
        if self.id:
            print('Callback is currently installed')
            return False
        self.id = OpenMaya.MEventMessage.addEventCallback(self.callback, self.function)
        return True
        
    def uninstall(self):
        if self.id:
            OpenMaya.MEventMessage.removeCallback(self.id)
            self.id = None
            return True
        else:
            #print('Callback not currently installed')
            return False

    def __del__(self):
        self.uninstall()
        
class get_maus_pp(ctypes.Structure):
    _fields_ = [("x", ctypes.c_ulong), ("y", ctypes.c_ulong)]

class mnt_DynSelection():
    def __init__(self):
        self.oldPos                     = None
        self.oldShape                   = None
        self.oldLocator                 = None
        self.initialOpacities           = []
        self.idleCallback               = CallbackHandler('idleVeryLow', self.dynSelection)
        self.newSceneCallBack           = CallbackHandler('PreFileNewOrOpened', self.delCallbacks)
        self.beforeSaveSceneCallback    = OpenMaya.MSceneMessage.addCallback(OpenMaya.MSceneMessage.kBeforeSave, self.beforeSaveCB)
        self.afterSaveSceneCallback     = OpenMaya.MSceneMessage.addCallback(OpenMaya.MSceneMessage.kAfterSave, self.afterSaveCB)

        self.idleCallback.install()
        self.newSceneCallBack.install()

        self.toggleVpIconBarButton(True)
        self.togglePoseScopeHilightState(True)

        self.legacyShapesState          = self.getLegacyShapesState()
        
        cmds.toggleLegacyShapes(s = False)

        cmds.iconTextCheckBox('mnt_poseTool', e = True, v = True)
        try:
            cmds.iconTextCheckBox('mnt_poseTool1', e = True, v = True)
        except:
            pass

        mel.eval('setObjectPickMask \"Surface\" false;')

    def getLegacyShapesState(self):
        iterator = OpenMaya.MItDag()

        while not iterator.isDone():
            MObj = iterator.currentItem()
            DnFn = OpenMaya.MFnDependencyNode(MObj)

            if DnFn.typeName == 'transform':
                path = iterator.getPath()

                if path.childCount() > 1:
                    zeroPathChildDnFn = OpenMaya.MFnDependencyNode(path.child(0))
                    
                    if zeroPathChildDnFn.typeName == 'mnt_poseScope':
                        for i in range(0, path.childCount()):
                            if path.child(i).apiType() == OpenMaya.MFn.kMesh or path.child(i).apiType() == OpenMaya.MFn.kNurbsCurve\
                            or path.child(i).apiType() == OpenMaya.MFn.kPluginShape or path.child(i).apiType() == OpenMaya.MFn.kNurbsSurface\
                            or path.child(i).apiType() == OpenMaya.MFn.kPluginLocatorNode:
                                
                                childDnFn = OpenMaya.MFnDependencyNode(path.child(i))

                                if childDnFn.typeName != 'mnt_poseScope':      
                                    visibilityPlug = childDnFn.findPlug('visibility', False)
                                    visibilityValue = visibilityPlug.asBool()                      
                                    iterator.isDone()
                                    return visibilityValue
            iterator.next()

        return None

    def __del__(self):
        self.delCallbacks()
        self.togglePoseScopeHilightState(False)

        if self.legacyShapesState != None:
            cmds.toggleLegacyShapes(s = self.legacyShapesState)
        
        try:
            del(self.initialOpacities)
        except:
            pass

        mel.eval('setObjectPickMask \"Surface\" true;')
    
    def beforeSaveCB(self, *args):
        self.idleCallback.uninstall()
        self.togglePoseScopeHilightState(False)

    def afterSaveCB(self, *args):
        self.idleCallback.install()
        self.togglePoseScopeHilightState(True)

    def delCallbacks(self, *args):
        self.toggleVpIconBarButton(False)
        cmds.iconTextCheckBox('mnt_poseTool', e = True, v = False)

        if cmds.iconTextCheckBox('mnt_poseTool1', q = True, ex = True):
            cmds.iconTextCheckBox('mnt_poseTool1', e = True, v = False)
            
        self.idleCallback.uninstall()
        self.newSceneCallBack.uninstall()

        try:
            OpenMaya.MMessage.removeCallback(self.beforeSaveSceneCallback)
            OpenMaya.MMessage.removeCallback(self.afterSaveSceneCallback)

        except:
            pass
        
    def mousePos(self, *args, **kwargs): 
        mpp = get_maus_pp()
        ctypes.windll.user32.GetCursorPos(ctypes.byref(mpp))
        uview               = OpenMayaUI.M3dView.active3dView()   
        active3dViewPos     = uview.getScreenPosition()
        cursor3dViewPosX    = mpp.x - active3dViewPos[0]
        cursor3dViewPosY    = mpp.y - active3dViewPos[1]

        return cursor3dViewPosX, cursor3dViewPosY

    def dynSelection(self, *args, **kwargs):
        if OpenMayaAnim.MAnimControl.isPlaying() == True:
            return

        else:
            cursorPos = self.mousePos()

            if cursorPos == self.oldPos:
                return
            else:
                self.oldPos = cursorPos
                pass

            try:
                shapesUnderCursor = cmds.hitTest(cmds.getPanel(underPointer = True), cursorPos[0], cursorPos[1])
            except:
                return
                
            MSelectionList = OpenMaya.MSelectionList()

            if self.oldShape:
                MSelectionList.add(self.oldShape)
                oldShapeObj = MSelectionList.getDependNode(0)
                oldShapeDNFn = OpenMaya.MFnDependencyNode(oldShapeObj)
                oldUserNode = oldShapeDNFn.userNode()
                MSelectionList.clear()

            elif self.oldLocator:
                MSelectionList.add(self.oldLocator)
                oldShapeObj = MSelectionList.getDependNode(0)
                oldShapeDNFn = OpenMaya.MFnDependencyNode(oldShapeObj)
                MSelectionList.clear()

            else:
                pass

            if len(shapesUnderCursor) > 0:                          
                shape = shapesUnderCursor[0]

                # Prevents an error when moving cursor on outliner.
                try:
                    MSelectionList.add(shape)
                except:
                    return
                # _________________________________________________

                shapeObj = MSelectionList.getDependNode(0)
                shapeDNfn = OpenMaya.MFnDependencyNode(shapeObj)
                userNode = shapeDNfn.userNode()

                if shapeDNfn.typeName == 'mnt_poseScope':
                    userNode.cursorPos = OpenMaya.MPoint(cursorPos)
                    if shape != self.oldShape :                        
                        userNode.isHighlighted = True
                        
                        cmds.dgdirty(shapeDNfn.name())

                        if self.oldShape:
                            oldUserNode.isHighlighted = False
                            cmds.dgdirty(oldShapeDNFn.name())
                            
                        self.oldShape = shape
                    else:
                        return
                    
                elif self.oldShape:
                        oldUserNode.isHighlighted = False
                        cmds.dgdirty(oldShapeDNFn.name())
                        self.oldShape = None

                elif shapeDNfn.typeName == 'mnt_locator':
                    if shape != self.oldLocator:
                        locatorHilightPlug = shapeDNfn.findPlug('hilight', False)
                        locatorHilightPlug.setBool(True)

                        userNode.isHilighted = True

                        if self.oldLocator:
                            oldLocatorHilightPlug = oldShapeDNFn.findPlug('hilight', False)
                            oldLocatorHilightPlug.setBool(False)
                        
                        self.oldLocator = shape
                else:
                    if self.oldLocator:
                        oldLocatorHilightPlug = oldShapeDNFn.findPlug('hilight', False)
                        oldLocatorHilightPlug.setBool(False)

                    self.oldLocator = None
            else:
                if self.oldShape:
                    oldUserNode.isHighlighted = False
                    cmds.dgdirty(oldShapeDNFn.name())
                    self.oldShape = None

                elif self.oldLocator:
                    oldLocatorHilightPlug = oldShapeDNFn.findPlug('hilight', False)
                    oldLocatorHilightPlug.setBool(False)

                    self.oldLocator = None
                else:
                    return
    
    def togglePoseScopeHilightState(self, state):
        iterator = OpenMaya.MItDependencyNodes()

        while not iterator.isDone():
            node = iterator.thisNode()
            nodeDnFn = OpenMaya.MFnDependencyNode(node)

            if nodeDnFn.typeName == 'mnt_poseScope':
                node = nodeDnFn.userNode()
                node.hilightModeState = state
                cmds.dgdirty(nodeDnFn.name())

            iterator.next()
        return
    
    def toggleVpIconBarButton(self, state):
        iconBar     = vpIconBar.Mnt_vpIconBar()
        panel_list  = cmds.getPanel(type = 'modelPanel')
        
        for panel in panel_list:            
            buttons = iconBar.get_mnt_vpButtons()
            for btn in buttons:
                if 'mnt_vp_togglePoseMode_%s' % panel in btn:
                    cmds.iconTextCheckBox(btn, e = True, v = state)
        return