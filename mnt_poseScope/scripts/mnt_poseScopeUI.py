import os
import json
from re import S
import maya.cmds as cmds
import maya.api.OpenMaya as OpenMaya

class mnt_poseScopeUI():
    def __init__(self):
        self.buildUI()

        # Install callbacks
        self.openSceneCallback      = OpenMaya.MEventMessage.addEventCallback('PreFileNewOrOpened', self.clearScriptTable)
        self.SceneOpenedCallback    = OpenMaya.MEventMessage.addEventCallback('SceneOpened', self.clearScriptTable)
        self.selectionCallback      = None
        # _________________

    def buildUI(self):
        iconPath = cmds.getModulePath(moduleName = 'mnt_poseScope') + '/icons/mntShelf/'
        windowwidth = 200
        buttonSize = 32

        if cmds.workspaceControl('mnt_poseScope_editor', ex = True):
            cmds.deleteUI('mnt_poseScope_editor')
        
        self.workspaceControl = cmds.workspaceControl('mnt_poseScope_editor', w = windowwidth, r = True, clp = False, vcc = self.closeUI)
        
        cmds.columnLayout(adj = True)
        cmds.text('Mnt poseScope Editor', fn = 'boldLabelFont', h = 32, ebg = True, bgc = (0.15, 0.15, 0.15))
        cmds.paneLayout('mntDenoiseToolPane', cn = 'vertical2')

        cmds.columnLayout(adj = True, w = 116)
        cmds.iconTextButton(style='iconAndTextVertical', l = 'Create PoseScope', i = iconPath + 'mnt_createPoseScope.png',\
            c = 'import maya.cmds as cmds\ncmds.createPoseScopeShape()', ann = 'Select some polySurface face components.\nThen select a transform node using the outliner and click button to create a poseScope.\n If no transform node is selected a default one is created.')
        cmds.iconTextButton(style='iconAndTextVertical', l = 'Mirror poseScope', i = iconPath + 'mnt_mirrorPoseScope.png',\
            c = 'import maya.cmds as cmds\ncmds.mirrorPoseScope()', ann = 'Creates a new mirrored poseScope\nfrom the selected one.')
        cmds.iconTextButton(style='iconAndTextVertical', l = 'Delete poseScope', i = iconPath + 'mnt_deletePoseScope.png',\
            c = cmds.deletePoseScope, ann = 'Delete poseScope from the selected transform node.')
        cmds.iconTextCheckBox(style='iconAndTextVertical', l = 'Edit poseScope', i = iconPath + 'mnt_editPoseScopeComponents.png',\
            onCommand = self.editPoseScopeComponentsOn, offCommand = self.editPoseScopeComponentsOff, ann = 'Select polySurface components associated\nto the selected poseScope.')
        cmds.iconTextButton(style='iconAndTextVertical', l = 'Transfert poseScopes', i = iconPath + 'mnt_transfertposeScopes.png',\
            c = 'cmds.transfertPoseScopes()', ann = 'Transfers poseScopes from  first selected polySurface A\nto a second selected polySurface B.')
        cmds.iconTextButton(style='iconAndTextVertical', l = 'Import poseScopes', i = iconPath + 'mnt_importPoseScopes.png',\
            c = self.importPoseScopeInfos, ann = 'Imports poseScopes from a json file.')
        cmds.iconTextButton(style='iconAndTextVertical', l = 'Export poseScopes', i = iconPath + 'mnt_exportPoseScopes.png',\
            c = self.savePoseScopeInfos, ann = 'Exports poseScopes to a json file.')
        cmds.setParent('..')

        cmds.columnLayout(adj = True, w = 415)

        cmds.text('PoseScopes Table', h = 24, bgc  =(0.2, 0.2, 0.2))
        cmds.button('getInfosControl', l = 'Get Posescopes', h = 32, c = self.updatePoseScopeTable)

        form = cmds.formLayout()
        table = cmds.scriptTable('table', rows = 0, columns = 4, label = [(1, 'Controller Name'), (2, 'Input Mesh'), (3, 'Opacity'), (4, 'Visibility')], h = 560,\
            cw = (2, 125), ed = True, cellChangedCmd = self.edit_cell, sm = 3, sb = 0, mee = True, udc = True)

        cmds.scriptTable('table', edit = True, cw = (1, 150))
        cmds.scriptTable('table', edit = True, cw = (2, 125))
        cmds.scriptTable('table', edit = True, cw = (3, 50))    
        cmds.scriptTable('table', edit = True, cw = (4, 60))    
        cmds.scriptTable('table', edit = True, selectionChangedCmd = self.cellSelected, cbc = self.setBackgroundColor)
        cmds.formLayout(form, edit = True, attachForm=[(table, 'top', 0), (table, 'left', 0), (table, 'right', 0),(table,'bottom', 0)])
        cmds.setParent('..')

        cmds.scriptTable('table', edit = True, rows = 17)

        posescopesSettings = cmds.frameLayout('Posescopes Settings', cll = True, cl = False, bgc = (0.15, 0.15, 0.15))
        cmds.colorSliderButtonGrp('setColor', label = 'PoseScope Color', buttonLabel = 'Apply', rgb = (1.0, 0.5, 0.0), symbolButtonDisplay = True, columnWidth = (5, 30),\
            adj = 2, cal = (1, 'left'), cw3 = (75, 10, 100), bc = self.changeColor, p = posescopesSettings)
        cmds.floatSliderButtonGrp('applyOpacity',label = 'Opacity', field = True, buttonLabel = 'Apply', symbolButtonDisplay = True, columnWidth = (5, 30),\
            adj = 2, cal = (1, 'left'), cw3 = (75, 10, 100), v = 0.05, s = 0.01, min = 0.0, max = 1.0, bc = self.applyOpacity, en = True, p = posescopesSettings)

        cmds.setParent('..')

    def editPoseScopeComponentsOn(self, *args):
        try:
            OpenMaya.MMessage.removeCallback(self.selectionCallback)
        except:
            pass

        cmds.editPoseScopeComponents()

        MSelectionList = OpenMaya.MGlobal.getActiveSelectionList()
        self.ctrlPath = MSelectionList.getDagPath(MSelectionList.length() - 1)

        return self.ctrlPath

    def editPoseScopeComponentsOff(self, *args):
        cmds.select(self.ctrlPath, add = True)
        cmds.createPoseScopeShape()
        cmds.select(cl = True)
        
        MNewSelectionList   = OpenMaya.MSelectionList()

        MNewSelectionList.add(self.ctrlPath)

        OpenMaya.MGlobal.setHiliteList(MNewSelectionList)
        OpenMaya.MGlobal.setSelectionMode(OpenMaya.MGlobal.kSelectObjectMode)

        self.updatePoseScopeTable()

        OpenMaya.MGlobal.selectCommand(MNewSelectionList, OpenMaya.MGlobal.kReplaceList)
        
        return

    def closeUI(self, *args):
        controlVisibility = cmds.workspaceControl('mnt_poseScope_editor', q = True, vis = True)

        if controlVisibility == False:
            try:
                OpenMaya.MMessage.removeCallback(self.openSceneCallback)
                OpenMaya.MMessage.removeCallback(self.SceneOpenedCallback)
                OpenMaya.MMessage.removeCallback(self.selectionCallback)
                OpenMaya.MGlobal.displayInfo('PoseScope Window Callbacks Deleted')
            except:
                pass
        else:
            return

    def clearScriptTable(self, *args):
        cmds.scriptTable('table', e = True, clearTable = True)
        cmds.scriptTable('table', e = True, selectedCells = [0, 0])

        for i in range(0, cmds.scriptTable('table', q = True, rows = True)):
            cmds.scriptTable('table', e = True, deleteRow = (i+1))

        cmds.scriptTable('table', edit = True, rows = 17)

    def selectControllerCells(self, *args):
        selectedControllers = []
        selectedRows        = []
        MSelectionList      = OpenMaya.MGlobal.getActiveSelectionList()

        if MSelectionList.length() == 0:
            cmds.scriptTable('table', e = True, selectedCells = [0,0])

        for i in range(0, MSelectionList.length()):
            try:
                shapePath   = MSelectionList.getDagPath(i).extendToShape(0)

                shapeNode   = shapePath.node()
                MDnFn       = OpenMaya.MFnDependencyNode(shapeNode)
                nodeType    = MDnFn.typeName

                if nodeType == 'mnt_poseScope':
                    try:
                        selectedControllers.append(MSelectionList.getDagPath(i).__str__())
                    except:
                        pass
            except:
                pass

        rowNumber = cmds.scriptTable('table', q = True, r = True)
        
        columnUnderPointer = cmds.scriptTable('table', q = True, underPointerColumn= True)

        if columnUnderPointer == 0:
            columnUnderPointer = 1

        for i in range(1, rowNumber):
            for j in range(0, len(selectedControllers)):

                try:
                    cellControllerName = cmds.scriptTable('table', q = True, cellIndex = [i, 1], cellValue = True)[0]
                except:
                    pass
                
                if selectedControllers[j] == cellControllerName:
                    selectedRows.append(i)
                    selectedRows.append(columnUnderPointer)

        if len(selectedRows) > 0:
            cmds.scriptTable('table', e = True, selectedCells = selectedRows)
        return

    def changeColor(self):
        colorValue = cmds.colorSliderButtonGrp('setColor', q = True, rgbValue = True)

        MSelectionList      = OpenMaya.MGlobal.getActiveSelectionList()

        if MSelectionList.length() == 0:
            selectedCells =  cmds.scriptTable('table', q = True, selectedCells = True)
            
            if selectedCells != None:
                
                for i in range(0, len(selectedCells), 2):
                    transformNode = cmds.scriptTable('table', cellIndex = (selectedCells[i], 1), q = True, cellValue = True)
                    transformNode = str(transformNode).replace('[', '').replace(']', '').replace('\'', '')
                    cmds.select(transformNode, add = True)
                MSelectionList      = OpenMaya.MGlobal.getActiveSelectionList()
            else:
                OpenMaya.MGlobal.displayError('Nothing selected! Please select some poseScopes first.')
                return
        
        for i in range(0, MSelectionList.length()):
            MObj = MSelectionList.getDependNode(i)
            MDagPath = OpenMaya.MDagPath.getAPathTo(MObj)
            shape = MDagPath.extendToShape()
            shapeSel = OpenMaya.MSelectionList()
            shapeSel.add(shape)
            shapeObj = shapeSel.getDependNode(0)
            shapeFnFn = OpenMaya.MFnDependencyNode(shapeObj)

            if shapeFnFn.typeName == 'mnt_poseScope':
                shapeFnFn.findPlug('colorR', False).setDouble(colorValue[0])
                shapeFnFn.findPlug('colorG', False).setDouble(colorValue[1])
                shapeFnFn.findPlug('colorB', False).setDouble(colorValue[2])
        
        self.selectCellsFromSelection()
        return

    def applyOpacity(self):
        opacityValue = cmds.floatSliderButtonGrp('applyOpacity', q = True, v = True)
        
        MSelectionList      = OpenMaya.MGlobal.getActiveSelectionList()

        if MSelectionList.length() == 0:
            selectedCells =  cmds.scriptTable('table', q = True, selectedCells = True)
            
            if selectedCells != None:
                
                for i in range(0, len(selectedCells), 2):
                    transformNode = cmds.scriptTable('table', cellIndex = (selectedCells[i], 1), q = True, cellValue = True)
                    transformNode = str(transformNode).replace('[', '').replace(']', '').replace('\'', '')
                    cmds.select(transformNode, add = True)
                MSelectionList      = OpenMaya.MGlobal.getActiveSelectionList()
            else:
                OpenMaya.MGlobal.displayError('Nothing selected! Please select some poseScopes first.')
                return
        
        for i in range(0, MSelectionList.length()):
            MObj = MSelectionList.getDependNode(i)
            MDagPath = OpenMaya.MDagPath.getAPathTo(MObj)
            shape = MDagPath.extendToShape()
            shapeSel = OpenMaya.MSelectionList()
            shapeSel.add(shape)
            shapeObj = shapeSel.getDependNode(0)
            shapeFnFn = OpenMaya.MFnDependencyNode(shapeObj)

            if shapeFnFn.typeName == 'mnt_poseScope':
                shapeFnFn.findPlug('opacity', False).setFloat(opacityValue)
            
        self.updatePoseScopeTable()
        OpenMaya.MGlobal.setActiveSelectionList(MSelectionList)
        self.selectCellsFromSelection()
        return

    def edit_cell(self, row, column, value):
        MSelectionList = OpenMaya.MGlobal.getActiveSelectionList()
        
        for i in range(0, MSelectionList.length()):
            MObj = MSelectionList.getDependNode(i)
            try:
                shapePath = OpenMaya.MDagPath().getAPathTo(MObj).extendToShape(0)
            except:
                pass

            shapeDNFn = OpenMaya.MFnDependencyNode(shapePath.node())

            if shapeDNFn.typeName != 'mnt_poseScope':
                continue
            
            opacityPlug = shapeDNFn.findPlug('opacity', False)

            if column == 3:
                opacityPlug.setFloat(float(value))
                            
        return 1

    def setBackgroundColor(self, row, column):
        try:
            ctrlShape = cmds.listRelatives(cmds.scriptTable('table', q = True, cellIndex = (row, 1), cellValue = True), s = True)[0]
        except:
            return

        try:    
            color = cmds.getAttr(ctrlShape + '.color')[0]
        except:
            pass

        try:
            opacity = cmds.getAttr(ctrlShape + '.opacity') + 0.02
        except:
            try:
                opacity = cmds.getAttr(ctrlShape + '.opacity')[0] + 0.02
            except:
                return

        if column == 1:
            if row%2 == 1:
                return (color[0] * 255 * opacity + 48, color[1] * 255 * opacity + 48, color[2] * 255 * opacity + 48)
            else:
                return (color[0] * 255 * opacity + 64, color[1] * 255 * opacity + 64, color[2] * 255 * opacity + 64)
    
        if column == 2:
            if row%2 == 1:
                return (32, 32, 32)

        if column == 3:
            if row%2 == 1:
                return (56, 56, 56)

        if column == 4:
            if cmds.scriptTable('table', q = True, cellIndex = (row, column), cellValue = True)[0] == 'True':
                if row%2 == 1:
                    return (48 + 64, 48 + 64, 64)
                else:
                    return (48 + 32, 48 + 32, 64)
            else:
                return (56, 56, 56)

    def cellSelected(self):
        if self.selectionCallback != None:
            try:
                OpenMaya.MMessage.removeCallback(self.selectionCallback)
            except:
                pass

        selectedCell =  cmds.scriptTable('table', q = True, selectedCells = True)
        
        cmds.select(cl = True)

        try:
            for i in range(0, len(selectedCell), 2):
                value = cmds.scriptTable('table', q = True, cellIndex = (selectedCell[i], 1), cellValue = True)
                cmds.select(value, add = True)
        except:
            pass
            
        self.selectionCallback = OpenMaya.MEventMessage.addEventCallback('SelectionChanged', self.selectControllerCells)
    
    def selectCellsFromSelection(self, *args):
        transformNodes  = []
        cellsToSelect   = []

        MSelectionList  = OpenMaya.MGlobal.getActiveSelectionList()
        selectionList   = MSelectionList.getSelectionStrings()
        rowNb           = cmds.scriptTable('table', q = True, r = True)
        columnNb        = cmds.scriptTable('table', q = True, c = True)

        for i in range(0, rowNb):
            transformNode = cmds.scriptTable('table', cellIndex = (i + 1, 1), q = True, cellValue = True)
            transformNode = str(transformNode).replace('[', '').replace(']', '').replace('\'', '')
            transformNodes.append(transformNode)
        
        for item in selectionList:
            for i in range(0, rowNb):
                if transformNodes[i] == item:
                    for j in range(0, columnNb):
                        cellsToSelect.append(i + 1)
                        cellsToSelect.append(j + 1)
        
        try:
            cmds.scriptTable('table', e = True, selectedCells = cellsToSelect)
        except:
            pass
        return

    def updatePoseScopeTable(self, *args):
        cmds.scriptTable('table', e = True, selectedCells = [0, 0])

        MSelectionList      = OpenMaya.MGlobal.getActiveSelectionList()

        if MSelectionList.length() == 0:
            return
        
        poseScopeInfos = self.getPoseScopesInfos2()

        if poseScopeInfos == None:
            return

        cmds.scriptTable('table', e = True, clearTable = True)

        for i in range(0, cmds.scriptTable('table', q = True, rows = True)):
            cmds.scriptTable('table', e = True, deleteRow = (i+1))

        if  len(poseScopeInfos[0]):
            cmds.scriptTable('table', edit = True, rows = len(poseScopeInfos[0]))
            
            for i in range(0, len(poseScopeInfos[0])):
                cmds.scriptTable('table', cellIndex = (i + 1, 1), edit = True, cellValue = poseScopeInfos[0][i])
                cmds.scriptTable('table', cellIndex = (i + 1, 2), edit = True, cellValue = poseScopeInfos[1][i])
                cmds.scriptTable('table', cellIndex = (i + 1, 3), edit = True, cellValue = round(poseScopeInfos[4][i], 3))
                isVisible = cmds.getAttr(cmds.scriptTable('table', q = True, cellIndex = (i + 1, 1), cellValue = True)[0] + '.visibility')
                
                cmds.scriptTable('table', edit = True, cellIndex = (i + 1, 4), cellValue = isVisible)
        else:
            return

        self.selectCellsFromSelection()

        if self.selectionCallback == None:
            self.selectionCallback      = OpenMaya.MEventMessage.addEventCallback('SelectionChanged', self.selectControllerCells)

        return

    def getRootNode(self, *args):
        parentName = None
        node = OpenMaya.MObject.kNullObj

        while parentName == None:
            if node == OpenMaya.MObject.kNullObj:
                MSelectionList = OpenMaya.MGlobal.getActiveSelectionList()
                if MSelectionList.length() == 0:
                    return None
                else:
                    node = MSelectionList.getDependNode(0)
            else:
                pass

            parentNode = OpenMaya.MFnDagNode(node).parent(0)
            parentDnFn = OpenMaya.MFnDependencyNode(parentNode)
            
            if parentDnFn.name() == 'world':
                parentName = OpenMaya.MFnDependencyNode(node).name()
                return node
            else:
                node = parentNode

    def getPoseScopes(self, inNode, *args):
        if not inNode:
            return

        poseScopesList = []

        MItDag = OpenMaya.MItDag()
        MItDag.reset(inNode)

        while not MItDag.isDone():
            node = MItDag.currentItem()
            nodeDNFn = OpenMaya.MFnDependencyNode(node)
            
            if nodeDNFn.typeName == 'mnt_poseScope':
                poseScopesList.append(node)

            MItDag.next()

        return poseScopesList

    def getPoseScopesInfos2(self, *args):
        outputCtrlList      = []
        outputMeshList      = []
        outputFaceCompList  = []
        outputColorList     = []
        outputOpacityList   = []
        outputHilightList   = []

        poseScopesList = self.getPoseScopes(self.getRootNode())

        if not poseScopesList:
            OpenMaya.MGlobal.displayError('No DAG node selected! Please select one.')
            return None

        for poseScopeObj in poseScopesList:
            # Finds poseScope parent transform node
            nodeDAG = OpenMaya.MFnDagNode(poseScopeObj)
            parentTransformName = OpenMaya.MFnDependencyNode(nodeDAG.parent(0)).name()
            outputCtrlList.append(parentTransformName)
            # ____________________________________

            # Gets inputs meshes
            poseScopeDNFn   = OpenMaya.MFnDependencyNode(poseScopeObj)
            inputMeshObj    = poseScopeDNFn.findPlug('inputMesh', False).connectedTo(True, False)[0].node()
            outputMeshList.append(OpenMaya.MFnDependencyNode(inputMeshObj).name())
            # __________________

            # Finds input faces components as string
            inputFacesPlug = poseScopeDNFn.findPlug('inputFaceComponents', False)
            componentsListData = OpenMaya.MFnComponentListData(inputFacesPlug.asMObject())
                
            string = ''

            for i in range(componentsListData.length()):
                component = componentsListData.get(i)
                singleIndexedComponent = OpenMaya.MFnSingleIndexedComponent(component)
                    
                string = string + ' ' + str(singleIndexedComponent.getElements()).replace('[', '').replace(']', '').replace(',', '')

            outputFaceCompList.append(string[1 : len(string)])
            # ______________________________________

            # Gets its color
            colorR = poseScopeDNFn.findPlug('colorR', False).asDouble()
            colorG = poseScopeDNFn.findPlug('colorG', False).asDouble()
            colorB = poseScopeDNFn.findPlug('colorB', False).asDouble()
            color = (colorR, colorG, colorB)
            outputColorList.append(color)
            # ______________

            # Gets its opacity properties
            opacity         = poseScopeDNFn.findPlug('opacity', False).asFloat()
            '''hilightOpacity  = poseScopeDNFn.findPlug('hilightOpacity', False).asFloat()'''
            hilightOpacity  = 0.5

            outputOpacityList.append(opacity)
            outputHilightList.append(hilightOpacity)
            # ___________________________

        return outputCtrlList, outputMeshList, outputFaceCompList, outputColorList, outputOpacityList, outputHilightList

    def savePoseScopeInfos(self, * args):
        poseScopesFile = cmds.fileDialog2(caption = 'Export poseScopes', ff = '*.json', dialogStyle = 2, fm = 0, okCaption = 'Export', dir = cmds.workspace(q = True, active = True))
        poseScopeInfos = self.getPoseScopesInfos2()

        if poseScopeInfos == None:
            OpenMaya.MGlobal.displayError('Please select a polySurface mesh before using this command.')
            return

        # Creates a json object
        json_obj = {}
        json_obj['poseScopes'] = []
        # _____________________

        # Creates a dictionnary from poseScopeInfos
        for i in range(0, len(poseScopeInfos[0])):
            json_obj['poseScopes'].append({
                'Controller' : poseScopeInfos[0][i],
                'Input Mesh' : poseScopeInfos[1][i],
                'ComponentsList' : poseScopeInfos[2][i],
                'Color' : poseScopeInfos[3][i],
                'Opacity' : poseScopeInfos[4][i]
            })
        # _________________________________________

        # Creates json file        
        with open(poseScopesFile[0], 'w') as f:
            json.dump(json_obj, f, indent = 4)
        
        OpenMaya.MGlobal.displayInfo('PoseScope infos exported.')
        # _________________
        return

    def importPoseScopeInfos(self, *args):
        poseScopesFile = cmds.fileDialog2(caption = 'Import poseScopes', dialogStyle = 2, fm = 1, okCaption = 'Import', dir = cmds.workspace(q = True, active = True) + '/data/')
        
        if not poseScopesFile:
            return
        
        with open(poseScopesFile[0]) as f:
            poseScopesData = json.load(f)
        
        for i in range(0, len(poseScopesData['poseScopes'])):
            controller      = poseScopesData['poseScopes'][i]['Controller']
            inputMesh       = poseScopesData['poseScopes'][i]['Input Mesh']
            componentList   = poseScopesData['poseScopes'][i]['ComponentsList'].split()
           
            # Creates poseScope
            cmds.select(cl = True)

            for j in range(0, len(componentList)):
                cmds.select(inputMesh + '.f[' + componentList[j] + ']', add = True)

            cmds.select(controller, add = True)
            cmds.createPoseScopeShape()

            cmds.select(controller, r = True)
            # _________________           

            # Sets poseScope properties
            selection = OpenMaya.MGlobal.getActiveSelectionList()
            poseScopeObj = selection.getDependNode(0)
            poseScopePath = OpenMaya.MDagPath.getAPathTo(poseScopeObj).extendToShape()
            poseScopeDNFn = OpenMaya.MFnDependencyNode(poseScopePath.node())
            poseScopeDNFn.findPlug('colorR', False).setDouble(poseScopesData['poseScopes'][i]['Color'][0])
            poseScopeDNFn.findPlug('colorG', False).setDouble(poseScopesData['poseScopes'][i]['Color'][1])
            poseScopeDNFn.findPlug('colorB', False).setDouble(poseScopesData['poseScopes'][i]['Color'][2])
            poseScopeDNFn.findPlug('opacity', False).setFloat(poseScopesData['poseScopes'][i]['Opacity'])
            # _________________________       
        return