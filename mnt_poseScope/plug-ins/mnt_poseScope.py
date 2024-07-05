import ctypes
import maya.api.OpenMaya as OpenMaya
import maya.api.OpenMayaUI as OpenMayaUI
import maya.api.OpenMayaRender as OpenMayaRender
import maya.api.OpenMayaAnim as OpenMayaAnim

maya_useNewAPI = True

class Mnt_poseScopeNode(OpenMaya.MPxSurfaceShape):
    kPluginNodeName             = 'mnt_poseScope'
    id                          = OpenMaya.MTypeId( 0xDAE6 )
    drawDbClassification       = "drawdb/subscene/Mnt_poseScopeNode"
    #drawDbClassification       = "drawdb/geometry/Mnt_poseScopeNode"
    drawRegistrantId            = "Mnt_poseScopeNodePlugin"

    inFaceComponentsAttribute   = OpenMaya.MObject()
    inMeshObjAttribute          = OpenMaya.MObject()
    colorAttribute              = OpenMaya.MObject()
    opacityAttribute            = OpenMaya.MObject()
    xRayModeAttribute           = OpenMaya.MObject()

    fsXRayMode                  = False
    doRefreshVtxBuffer          = True
    doRefreshIdxBuffer          = True

    isHighlighted               = False
    hilightModeState            = False

    cursorPos                   = OpenMaya.MPoint()

    def __init__(self):
        OpenMaya.MPxSurfaceShape.__init__(self)
        self.BBox = OpenMaya.MBoundingBox()

    @staticmethod
    def creator():
        return Mnt_poseScopeNode()
 
    @staticmethod
    def initialize():
        numericAttributeFn = OpenMaya.MFnNumericAttribute()
        typedAttributeFn = OpenMaya.MFnTypedAttribute()

        # Defines the input and output attributes as static variables in our plug-in class.
        Mnt_poseScopeNode.inFaceComponentsAttribute = typedAttributeFn.create('inputFaceComponents', 'inputFaceComponents', OpenMaya.MFnData.kComponentList)
        typedAttributeFn.hidden   = False
        typedAttributeFn.storable = True
        typedAttributeFn.writable = True
        Mnt_poseScopeNode.addAttribute(Mnt_poseScopeNode.inFaceComponentsAttribute)

        Mnt_poseScopeNode.inMeshObjAttribute = typedAttributeFn.create('inputMesh', 'inputMesh', OpenMaya.MFnData.kMesh, OpenMaya.MObject.kNullObj)
        typedAttributeFn.hidden      = False
        typedAttributeFn.storable    = True
        typedAttributeFn.writable    = True
        Mnt_poseScopeNode.addAttribute(Mnt_poseScopeNode.inMeshObjAttribute)

        Mnt_poseScopeNode.colorAttribute = numericAttributeFn.createColor('color', 'color')
        numericAttributeFn.writable     = True
        numericAttributeFn.channelBox   = True
        numericAttributeFn.storable     = True
        numericAttributeFn.hidden       = False
        Mnt_poseScopeNode.addAttribute(Mnt_poseScopeNode.colorAttribute)

        Mnt_poseScopeNode.opacityAttribute = numericAttributeFn.create('opacity', 'opacity', OpenMaya.MFnNumericData.kFloat, 0.05)
        numericAttributeFn.writable     = True
        numericAttributeFn.channelBox   = True
        numericAttributeFn.storable     = True
        numericAttributeFn.hidden       = False
        numericAttributeFn.keyable = False        
        numericAttributeFn.setMin(0.0)
        numericAttributeFn.setMax(1.0)   
        Mnt_poseScopeNode.addAttribute(Mnt_poseScopeNode.opacityAttribute)

        Mnt_poseScopeNode.xRayModeAttribute = numericAttributeFn.create('xRayMode', 'xRayMode', OpenMaya.MFnNumericData.kBoolean, False)
        numericAttributeFn.writable     = True
        numericAttributeFn.channelBox   = True
        numericAttributeFn.storable     = True
        numericAttributeFn.hidden       = False
        numericAttributeFn.keyable = False        
        Mnt_poseScopeNode.addAttribute(Mnt_poseScopeNode.xRayModeAttribute)

    def isBounded(self):
        return True

    def boundingBox(self):
        return self.BBox

    def getShapeSelectionMask(self):  
        selType = OpenMaya.MSelectionMask.kSelectLocators
        return OpenMaya.MSelectionMask(selType)

    def connectionMade(self, plug, otherPlug, asSrc):
        if not asSrc and plug.attribute() == Mnt_poseScopeNode.inFaceComponentsAttribute:
            self.doRefreshIdxBuffer = True

        if not asSrc and plug.attribute() == Mnt_poseScopeNode.inMeshObjAttribute:
            self.doRefreshVtxBuffer = True

        self.getFaceComponents()
        return

    def setDependentsDirty(self, plug, plugArray):
        if plug.attribute() == Mnt_poseScopeNode.xRayModeAttribute:
            if plug.asBool() == False:
                self.fsXRayMode = True
            else:
                self.fsXRayMode = False

        if plug.attribute() == Mnt_poseScopeNode.inFaceComponentsAttribute:
            self.doRefreshIdxBuffer = True
        
        if plug.attribute() == Mnt_poseScopeNode.inMeshObjAttribute:
            self.doRefreshVtxBuffer = True
        return
    
    def getFaceComponents(self):
        inputFaceComponentObj       = OpenMaya.MFnDependencyNode(self.thisMObject()).findPlug('inputFaceComponents', False).asMObject()
        inputFaceComponentsListFn   = OpenMaya.MFnComponentListData(inputFaceComponentObj)
        self.fComponent                  = OpenMaya.MFnSingleIndexedComponent()

        self.fComponent.create(OpenMaya.MFn.kMeshPolygonComponent)

        for i in range(0, inputFaceComponentsListFn.length()):
            inputFaceComponentsObj      = inputFaceComponentsListFn.get(i)
            tmpSingleIndexedComponent = OpenMaya.MFnSingleIndexedComponent(inputFaceComponentsObj)
            elements = tmpSingleIndexedComponent.getElements()
            self.fComponent.addElements(elements)

        return
    
    def postConstructor(self):
        OpenMaya.MEventMessage.addEventCallback('Undo', self.undoCallback)
        OpenMaya.MEventMessage.addEventCallback('Redo', self.undoCallback)
        return
    
    def undoCallback(self, *args):
        self.doRefreshVtxBuffer = True

# MPxDrawOverride implementation
class Mnt_poseScopeNodeData(OpenMaya.MUserData):
    def __init__(self):
        OpenMaya.MUserData.__init__(self, False) ## don't delete after draw

class Mnt_poseScopeNodeDrawOverride(OpenMayaRender.MPxDrawOverride):
    @staticmethod
    def creator(obj):
        return Mnt_poseScopeNodeDrawOverride(obj)
    
    @staticmethod
    def draw(context, data):
        return
    
    def __init__(self, obj):
        OpenMayaRender.MPxDrawOverride.__init__(self, obj, Mnt_poseScopeNodeDrawOverride.draw)

        self.node                           = OpenMaya.MFnDependencyNode(obj)
        self.userNode                       = self.node.userNode()
        self.MObj                           = obj
        self.inputMeshFn                    = None
        self.displayMeshFn                  = None

        self.matrix                         = None
        self.color                          = OpenMaya.MColor()
        self.fComponent                     = None
        self.inputFacesPositionBuffer       = OpenMaya.MPointArray()

    def getInputMeshFn(self):
        inputMeshPlug   = self.node.findPlug('inputMesh', False)
        connections   = inputMeshPlug.connectedTo(True, False)

        for i in range(len(connections)):
            node = connections[i].node()

            if node.hasFn(OpenMaya.MFn.kMesh):
                self.shape              = node
                nodePath                = OpenMaya.MDagPath().getAPathTo(node)
                self.inputMeshMatrix    = nodePath.exclusiveMatrix()
                self.inputMeshFn        = OpenMaya.MFnMesh(nodePath)
                self.displayMeshFn      = self.inputMeshFn

                nodeDnFn                        = OpenMaya.MFnDependencyNode(node)
                displaySmoothMeshPlug           = nodeDnFn.findPlug('displaySmoothMesh', False)
                self.displaySmoothMeshStatut    = displaySmoothMeshPlug.asInt()

                if self.displaySmoothMeshStatut > 0:
                    outSmoothMeshPlug   = nodeDnFn.findPlug('outSmoothMesh', False)
                    self.displayMeshFn  = OpenMaya.MFnMesh(outSmoothMeshPlug.asMObject())
                    
                break
        return
    
    def updateComponentList(self):
        try:
            self.divisions  = self.inputMeshFn.getSmoothMeshDisplayOptions().divisions
        except:
            return
        
        if self.displaySmoothMeshStatut > 0:
            if self.divisions != self.cachedDivisions or self.fMesh.doRefreshIdxBuffer == True:
                indicesList = self.fMesh.fComponent.getElements()
                newFaceIds  = []
                maxId = 0

                if self.divisions == 0:
                    return
                
                for i in range(0, self.inputMeshFn.numPolygons):
                    numSides    = len(self.inputMeshFn.getPolygonVertices(i))
                    idsList     = list(range(maxId, maxId + numSides*(pow(4, self.divisions-1))))
                    newFaceIds.append(idsList)
                    maxId = idsList[-1] + 1

                newIndicesList = []

                for index in indicesList:
                    newindices = newFaceIds[index]
                    newIndicesList.append(newindices)
                
                newIndicesList = sum(newIndicesList, [])

                singleIndexedComponentFn = OpenMaya.MFnSingleIndexedComponent()
                singleIndexedComponentFn.create(OpenMaya.MFn.kMeshPolygonComponent)
                singleIndexedComponentFn.addElements(newIndicesList)
                
                self.fComponent = singleIndexedComponentFn
                self.cachedDivisions = self.divisions
            else:
                self.fComponent = self.fComponent
        else:
            self.fComponent = self.userNode.fComponent
            self.cachedDivisions = 0

        numTriangles    = 0

        facesSet = self.fComponent.getElements()
    
        for i in facesSet:
            numVerts = len(self.displayMeshFn.getPolygonVertices(i))

            if numVerts > 2:
                numTriangles    += numVerts - 2

        self.totalVerts = 3 * numTriangles

        return

    def getMatrix(self):
        path = OpenMaya.MDagPath.getAPathTo(self.MObj)
        self.matrix = path.exclusiveMatrixInverse()	

        return 
    
    def manageShapeColor(self):
        hilightPlug     = self.node.findPlug('hilight', False)

        if hilightPlug.asBool() == True:
            self.color = OpenMaya.MColor((0.5, 1.0, 0.2, 1.0))
        else:
            self.color = OpenMaya.MColor((1.0, 0.5, 0.1, 0.5))
            
        return

    def rebuildGeometryBuffers(self, data):
        self.clearGeometryBuffers()

        try:
            facesSet            = self.fComponent.getElements()
            inputMeshTriangles  = self.displayMeshFn.getTriangles()
        except:
            print('Error')
            return

        # Acquire vertex buffer ressources
        vid = 0

        for i in facesSet:
            faceTriNb = inputMeshTriangles[0][i]
            
            for j in range(0, faceTriNb):
                triVert = self.displayMeshFn.getPolygonTriangleVertices(i, j)

                for k in triVert:
                    point = self.displayMeshFn.getPoint(k).__mul__(self.matrix)
                    self.inputFacesPositionBuffer.append(point)
                    vid += 1
        # ________________________________

        self.userNode.doRefreshVtxBuffer = False
        self.userNode.doRefreshIdxBuffer = False

        return

    def clearGeometryBuffers(self, *args):
        self.inputFacesPositionBuffer.clear()

    def prepareForDraw(self, objPath, cameraPath, frameContext, oldData):        
        data = oldData
        if not isinstance(data, Mnt_poseScopeNode):
            data = Mnt_poseScopeNodeData()

        if OpenMayaAnim.MAnimControl.isPlaying() == True:
            self.userNode.doRefreshVtxBuffer = True
            self.userNode.doRefreshIdxBuffer = True
            return
            
        elif OpenMayaRender.MFrameContext.inUserInteraction() == True:
            self.userNode.doRefreshVtxBuffer = True
            self.userNode.doRefreshIdxBuffer = True
            return

        self.getInputMeshFn()
        self.updateComponentList()

        self.getMatrix()

        self.manageShapeColor()
            
        if self.userNode.doRefreshVtxBuffer == True:
            self.rebuildGeometryBuffers(data)

        if self.userNode.isHighlighted == True:
            data.color = OpenMaya.MColor((1.0, 0.5, 0.1, 1.0))
        else:
            data.color = OpenMaya.MColor((0.1, 1.0, 0.1, 0.01))

        return data
    
    def hasUIDrawables(self):
        return True

    def addUIDrawables(self, objPath, drawManager, frameContext, data):
        if not isinstance(data, Mnt_poseScopeNodeData):
            return

        drawManager.beginDrawable(OpenMayaRender.MUIDrawManager.kSelectable)
        drawManager.setDepthPriority(21)
        drawManager.setColor(data.color)
        drawManager.mesh(OpenMayaRender.MUIDrawManager.kTriangles, self.inputFacesPositionBuffer)
        drawManager.endDrawable()
# ______________________________
    
# MPxSubSceneOverride implementation
class Mnt_poseScopeSubSceneOverride(OpenMayaRender.MPxSubSceneOverride):
    sShadedName = 'poseScopeShader'
    Mnt_poseScopeNode_inputMeshDirtyCallback = None

    @staticmethod
    def creator(obj):
        return Mnt_poseScopeSubSceneOverride(obj)

    def __init__(self, obj):
        OpenMayaRender.MPxSubSceneOverride.__init__(self, obj)

        self.node                           = OpenMaya.MFnDependencyNode(obj)
        self.fMesh                          = self.node.userNode()
        self.MObj                           = obj
        self.inputMeshFn                    = None
        self.cachedDivisions = 0
        self.inputMeshPath                  = None
        self.inputMeshParentPath            = None
        self.displayMeshFn                  = None

        self.fComponent                     = None
        self.shader                         = None
        self.shaderColor                    = []
        self.shaderOpacity                  = None  
        self.inputFacesPositionBuffer       = None
        self.inputFacesShadedIndexBuffer    = None
        self.inputMeshMatrix                = None

        self.cachedVertices = OpenMaya.MPointArray()

    def getInputMeshFn(self):
        inputMeshPlug   = self.node.findPlug('inputMesh', False)
        connections   = inputMeshPlug.connectedTo(True, False)

        for i in range(len(connections)):
            node = connections[i].node()

            if node.hasFn(OpenMaya.MFn.kMesh):
                self.shape              = node
                nodePath                = OpenMaya.MDagPath().getAPathTo(node)
                self.inputMeshMatrix    = nodePath.exclusiveMatrix()
                self.inputMeshFn        = OpenMaya.MFnMesh(nodePath)
                self.displayMeshFn      = self.inputMeshFn

                nodeDnFn                        = OpenMaya.MFnDependencyNode(node)
                displaySmoothMeshPlug           = nodeDnFn.findPlug('displaySmoothMesh', False)
                self.displaySmoothMeshStatut    = displaySmoothMeshPlug.asInt()

                if self.displaySmoothMeshStatut > 0:
                    outSmoothMeshPlug   = nodeDnFn.findPlug('outSmoothMesh', False)
                    self.displayMeshFn  = OpenMaya.MFnMesh(outSmoothMeshPlug.asMObject())
                    
                break
        return
    
    def updateComponentList(self):
        try:
            self.divisions  = self.inputMeshFn.getSmoothMeshDisplayOptions().divisions
        except:
            return
        
        if self.displaySmoothMeshStatut > 0:
            if self.divisions != self.cachedDivisions or self.fMesh.doRefreshIdxBuffer == True:
                indicesList = self.fMesh.fComponent.getElements()
                newFaceIds  = []
                maxId = 0

                if self.divisions == 0:
                    return
                
                for i in range(0, self.inputMeshFn.numPolygons):
                    numSides    = len(self.inputMeshFn.getPolygonVertices(i))
                    idsList     = list(range(maxId, maxId + numSides*(pow(4, self.divisions-1))))
                    newFaceIds.append(idsList)
                    maxId = idsList[-1] + 1

                newIndicesList = []

                for index in indicesList:
                    newindices = newFaceIds[index]
                    newIndicesList.append(newindices)
                
                newIndicesList = sum(newIndicesList, [])

                singleIndexedComponentFn = OpenMaya.MFnSingleIndexedComponent()
                singleIndexedComponentFn.create(OpenMaya.MFn.kMeshPolygonComponent)
                singleIndexedComponentFn.addElements(newIndicesList)
                
                self.fComponent = singleIndexedComponentFn
                self.cachedDivisions = self.divisions
            else:
                self.fComponent = self.fComponent
        else:
            self.fComponent = self.fMesh.fComponent
            self.cachedDivisions = 0

        numTriangles    = 0

        facesSet = self.fComponent.getElements()
    
        for i in facesSet:
            numVerts = len(self.displayMeshFn.getPolygonVertices(i))

            if numVerts > 2:
                numTriangles    += numVerts - 2

        self.totalVerts = 3 * numTriangles

        return

    def supportedDrawAPIs(self):
        return OpenMayaRender.MRenderer.kAllDevices
    
    def requiresUpdate(self, container, frameContext):
        self.shaderColor    = self.node.findPlug('color', False).asMDataHandle().asFloat3()
        self.shaderOpacity  = self.node.findPlug('opacity', False).asFloat()

        # Changes the shader opacity if the poseScope shape parent is selected.
        MActiveSel  = OpenMaya.MGlobal.getActiveSelectionList()
        MFnDagNode  = OpenMaya.MFnDagNode(self.MObj)
        MObjParent  = MFnDagNode.parent(0)
        MFnParent   = OpenMaya.MFnDependencyNode(MObjParent)
        self.MParentPath = OpenMaya.MDagPath.getAPathTo(MObjParent)

        shadedItem = container.find(self.sShadedName)

        if shadedItem:            
            shader = shadedItem.getShader()
        else:
            return True

        if  MActiveSel.hasItem(self.MParentPath) and self.node.findPlug('visibility', False).asBool() == True:
            shader.setParameter('solidColor', [self.shaderColor[0], self.shaderColor[1], self.shaderColor[2], self.shaderOpacity + 0.25])

        # It's where the hilighting occurs when curosr is on the controller
        elif self.fMesh.isHighlighted == True:
            shader.setParameter('solidColor', [self.shaderColor[0], self.shaderColor[1], self.shaderColor[2], self.shaderOpacity + 0.7])
        # _________________________________________________________________

        else:
            if MFnParent.findPlug('visibility', False).asBool() == False or self.node.findPlug('visibility', False).asBool() == False or self.fMesh.hilightModeState == True:
                shader.setParameter('solidColor', [self.shaderColor[0], self.shaderColor[1], self.shaderColor[2], 0.0])
            else:
                shader.setParameter('solidColor', [self.shaderColor[0], self.shaderColor[1], self.shaderColor[2], self.shaderOpacity])  
        # _____________________________________________________________________

        # Change renderItem depthPriority depending on  xRayMode attribute
        if self.fMesh.fsXRayMode == True:
            shadedItem.setDepthPriority(1000000)
        else:
            shadedItem.setDepthPriority(21)
        # ________________________________________________________________
        
        # Enable update according to user interactions
        if not frameContext.inUserInteraction():
            if self.fMesh.doRefreshVtxBuffer == True:
                return True
            else:
                shadedItem.enable(True)
                return False
        else:
            self.fMesh.doRefreshVtxBuffer = True
            shadedItem.enable(False)
            return False
        # ____________________________________________

    def update(self, container, frameContext):
        self.getInputMeshFn()
        self.manageRenderItems(container, frameContext)
        
    def furtherUpdateRequired(self, frameContext):
        return False

    def manageRenderItems(self, container, frameContext):
        # Creates shader that will be used by the poseScope shape.
        shaderManager   = OpenMayaRender.MRenderer.getShaderManager()
        if not shaderManager:
            return
  
        if not self.shader:
            self.shader = shaderManager.getStockShader(OpenMayaRender.MShaderManager.k3dSolidShader)
            self.shader.setParameter('solidColor', [self.shaderColor[0], self.shaderColor[1], self.shaderColor[2], self.shaderOpacity])      

        self.shader.setIsTransparent(True)
        # ________________________________________________________

        # Creates the renderItem
        shadedItem = container.find(self.sShadedName)
        if not shadedItem:
            shadedItem = OpenMayaRender.MRenderItem.create(self.sShadedName, OpenMayaRender.MRenderItem.DecorationItem, OpenMayaRender.MGeometry.kTriangles)
            shadedItem.setDrawMode(OpenMayaRender.MGeometry.kAll)
            shadedItem.setExcludedFromPostEffects(True)
            shadedItem.setDepthPriority(21)
            shadedItem.setCastsShadows(False)
            shadedItem.setReceivesShadows(False)
            shadedItem.setAllowIsolateSelectCopy(True)
            shadedItem.setWantConsolidation(True)
            shadedItem.setWantSubSceneConsolidation(True)
            container.add(shadedItem)
        
        shadedItem.setShader(self.shader)
        shadedItem.enable(True)
        # ______________________

        # Set up shared geometry if necessary.
        #if self.fMesh.doRefreshVtxBuffer == True:
        self.updateComponentList()
        self.rebuildGeometryBuffers()
        # ____________________________________

        buffers = OpenMayaRender.MVertexBufferArray()
        try:
            buffers.append(self.inputFacesPositionBuffer, 'positions')
        except:
            return
        

        self.setGeometryForRenderItem(shadedItem, buffers, self.inputFacesShadedIndexBuffer, None)
        shadedItem.setMatrix(self.inputMeshMatrix)
        self.fMesh.BBox = shadedItem.boundingBox().transformUsing(self.MParentPath.inclusiveMatrixInverse())
        
    def rebuildGeometryBuffers(self):
        self.clearGeometryBuffers()

        try:
            facesSet            = self.fComponent.getElements()
            inputMeshTriangles  = self.displayMeshFn.getTriangles()
        except:
            return

        # Acquire vertex buffer ressources
        posDesc = OpenMayaRender.MVertexBufferDescriptor('', OpenMayaRender.MGeometry.kPosition, OpenMayaRender.MGeometry.kFloat, 3)
        self.inputFacesPositionBuffer = OpenMayaRender.MVertexBuffer(posDesc)

        positionDataAddress = self.inputFacesPositionBuffer.acquire(self.totalVerts, True)   
        positionData        = ((ctypes.c_float * 3) * self.totalVerts).from_address(positionDataAddress)

        vid = 0 

        for i in facesSet:
            faceTriNb = inputMeshTriangles[0][i]
            
            for j in range(0, faceTriNb):
                triVert = self.displayMeshFn.getPolygonTriangleVertices(i, j)

                for k in triVert:
                    point = self.displayMeshFn.getPoint(k)
                    positionData[vid][0] = point[0]
                    positionData[vid][1] = point[1]
                    positionData[vid][2] = point[2]    
                    vid += 1

        self.inputFacesPositionBuffer.commit(positionDataAddress)
        positionDataAddress = None
        # ________________________________

        self.fMesh.doRefreshVtxBuffer = False
        self.fMesh.doRefreshIdxBuffer = False

        return

    def clearGeometryBuffers(self, *args):
        self.inputFacesPositionBuffer       = None

    def hasUIDrawables(self):
        return True
    
    def areUIDrawablesDirty(self):
        return True
    
    def addUIDrawables(self, drawManager, frameContext):
        if self.fMesh.isHighlighted == True and OpenMayaAnim.MAnimControl.isPlaying() == False and frameContext.inUserInteraction() == False:
            view = OpenMayaUI.M3dView.active3dView()
            height = view.portHeight()
            matrix = self.MParentPath.inclusiveMatrixInverse()
            textPosition = OpenMaya.MPoint((self.fMesh.cursorPos[0], height - self.fMesh.cursorPos[1], 0.1, 1.0)).__mul__(matrix)

            drawManager.beginDrawable(OpenMayaRender.MUIDrawManager.kNonSelectable)
            drawManager.setColor(OpenMaya.MColor((0.5, 0.5, 0.5, 1.0)))        
            #drawManager.setColor(OpenMaya.MColor((self.shaderColor[0], self.shaderColor[1], self.shaderColor[2], 1.0)))        
            drawManager.setFontSize(12)
            drawManager.setFontWeight(87)
            drawManager.text2d(textPosition, str(self.MParentPath), OpenMayaRender.MUIDrawManager.kLeft)
            drawManager.endDrawable()
        else:
            return
        
        return
# __________________________________

# Needed for registtering the node shape
class Mnt_poseScopeNodeUI(OpenMayaUI.MPxSurfaceShapeUI):
    @staticmethod
    def creator():
        return Mnt_poseScopeNodeUI()

    def __init__(self):
        OpenMayaUI.MPxSurfaceShapeUI.__init__(self)
# ______________________________________
        
# Plugin Commands
# Creates poseScopeShape command
class Mnt_CreatePoseScopeShapeCmd(OpenMaya.MPxCommand):
    kPluginCmdName = 'createPoseScopeShape'

    def __init__(self):
        OpenMaya.MPxCommand.__init__(self)
        self.groupNodeObj = None
        self.poseScopeDagNodeObj = None
        self.poseScopeShapeObj = None

    @staticmethod
    def creator():
        return Mnt_CreatePoseScopeShapeCmd()

    def isUndoable(self):
        return True

    def doIt(self, args):
        self.redoIt()

    def undoIt(self):
        OpenMaya.MGlobal.deleteNode(self.groupNodeObj)
        try:
            OpenMaya.MGlobal.deleteNode(self.poseScopeDagNodeObj)
        except:
            OpenMaya.MGlobal.deleteNode(self.poseScopeShapeObj)
        return
    
    def redoIt(self):
        components = OpenMaya.MObject()
        MSelectionList      = OpenMaya.MGlobal.getActiveSelectionList()
        transformNode       = None
                
        componentsListData = OpenMaya.MFnComponentListData()
        componentsListObj = componentsListData.create()

        if MSelectionList.length() == 0:
            OpenMaya.MGlobal.displayError('Nothing selected! Please select some polySurface faces components.')
            return

        for i in range(0, MSelectionList.length()):
            if MSelectionList.getComponent(i)[1].apiType() != OpenMaya.MFn.kMeshPolygonComponent:
                transformNode = MSelectionList.getDependNode(i)
                break
            
        for i in range(0, MSelectionList.length()):
            components      = MSelectionList.getComponent(i)
            componentType   = components[1].apiType()
            
            if componentType != OpenMaya.MFn.kMeshPolygonComponent:
                #OpenMaya.MGlobal.displayError('Selection is not of face type! Please select some polySurface face components')
                pass

            if componentType == OpenMaya.MFn.kMeshPolygonComponent:
                # Gets parent DAG object
                shapeObj = MSelectionList.getDependNode(0)
                shapeNode = OpenMaya.MFnDependencyNode(shapeObj)
                # ______________________

                # Gets components list data from selection
                componentsListData.add(components[1])
                # ________________________________________
            
        # Creates mnt_poseScope DAG node.
        DGModifier                  = OpenMaya.MDGModifier()
        poseScopeDagNodeFn          = OpenMaya.MFnDagNode()
        self.poseScopeDagNodeObj    = poseScopeDagNodeFn.create('mnt_poseScope')
        poseScopeNodePath           = OpenMaya.MFnDagNode(self.poseScopeDagNodeObj).getPath().extendToShape()
        poseScopeNode               = OpenMaya.MFnDependencyNode(poseScopeNodePath.node())
        poseScopeNode.findPlug('colorR', False).setDouble(1.0)
        poseScopeNode.findPlug('colorG', False).setDouble(0.75)
        poseScopeNode.findPlug('colorB', False).setDouble(0.0)
        poseScopeNode.findPlug('opacity', False).setFloat(0.05)
        poseScopeNode.findPlug('inputFaceComponents', False).setMObject(componentsListObj)#
        # _______________________________
        
        # Creates connections.
        DGModifier.connect(shapeNode.findPlug('outMesh', False), poseScopeNode.findPlug('inputMesh', False))
        DGModifier.doIt()
        # ____________________

        # If a transform node is selected, parent the poseScope shape to it
        if transformNode:
            shapeSel = OpenMaya.MSelectionList()
            shapeSel.add(OpenMaya.MFnDagNode(self.poseScopeDagNodeObj).getPath().extendToShape())
            self.poseScopeShapeObj = shapeSel.getDependNode(0)
            lastSelDagNode = OpenMaya.MFnDagNode(transformNode)

            for i in range(0, lastSelDagNode.childCount()):
                try:
                    childDNFn = OpenMaya.MFnDependencyNode(lastSelDagNode.child(i))
                    if childDNFn.typeName == 'mnt_poseScope':                        
                        poseScopeNode.findPlug('colorR', False).setDouble(childDNFn.findPlug('colorR', False).asDouble())
                        poseScopeNode.findPlug('colorG', False).setDouble(childDNFn.findPlug('colorG', False).asDouble())
                        poseScopeNode.findPlug('colorB', False).setDouble(childDNFn.findPlug('colorB', False).asDouble())
                        poseScopeNode.findPlug('opacity', False).setFloat(childDNFn.findPlug('opacity', False).asFloat())
                        '''poseScopeNode.findPlug('hilightOpacity', False).setFloat(childDNFn.findPlug('hilightOpacity', False).asFloat())'''

                        OpenMaya.MGlobal.deleteNode(lastSelDagNode.child(i))
                except:
                    pass

            lastSelDagNode.addChild(self.poseScopeShapeObj, 0, False)
            OpenMaya.MGlobal.deleteNode(self.poseScopeDagNodeObj)
        # _________________________________________________________________

        OpenMaya.MPxCommand.setResult(str(poseScopeNodePath))
        return
# ______________________________

# Mirror Pose Scope Command
class Mnt_mirrorPoseScopeCmd(OpenMaya.MPxCommand):
    kPluginCmdName = 'mirrorPoseScope'

    def __init__(self):
        OpenMaya.MPxCommand.__init__(self)
        self.groupNodeObj           = None
        self.poseScopeDagNodeObj    = None

    @staticmethod
    def creator():
        return Mnt_mirrorPoseScopeCmd()
    
    def isUndoable(self):
        return True
    
    def doIt(self, *args):
        self.redoIt()
    
    def undoIt(self):
        OpenMaya.MGlobal.deleteNode(self.groupNodeObj)
        OpenMaya.MGlobal.deleteNode(self.poseScopeDagNodeObj)

    def oppositeNode(self, MDagPath):
        if '_L_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_L_', '_R_')
        elif '_l_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_l_', '_r_')
        elif 'L_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('L_', 'R_')
        elif 'l_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('l_', 'r_')
        elif '_L' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_L', '_R')
        elif '_l' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_l', '_r')
        elif '_R_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_R_', '_L_')
        elif '_r_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_r_', '_l_')
        elif 'R_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('R_', 'L_')
        elif 'r_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('r_', 'l_')
        elif '_R' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_R', '_L')
        elif '_r' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_r', '_l')
        else:
            oppositeTransformNode = MDagPath.__str__() + "_copy"

        return
        
    def redoIt(self):
        ''' 
        This method helps the user to create a symmetrical poseScope on a symmetrical geometry
        The geometry should have an identity transformation matrix
        '''

        inputMeshFn     = None
        inputMeshShape  = None
        facesSingleIndexedComponent = OpenMaya.MFnSingleIndexedComponent()
        facesComponentsObj = facesSingleIndexedComponent.create(OpenMaya.MFn.kMeshPolygonComponent)

        MSelection      = OpenMaya.MGlobal.getActiveSelectionList()
        
        if MSelection.length() == 0:
            OpenMaya.MGlobal.displayError('Nothing selected. Please select a posescope controller first.')
            return

        # Loops over of the selected nodes
        for i in range(MSelection.length()):

            # If nothing selected, display error and returns
            try:
                MObj = MSelection.getDependNode(i)
            except:
                OpenMaya.MGlobal.displayError('Nothing selected. Please select a posescope controller first.')
                return

        MDagPath        = OpenMaya.MDagPath.getAPathTo(MObj)

        for i in range(MDagPath.childCount()):
            child = MDagPath.child(i)

            if child.apiTypeStr != 'kPluginShape':
                continue

            childFn = OpenMaya.MFnDependencyNode(child)

            # When a poseScope is found, we can get its inputs nodes and stop the loop
            if childFn.typeName == 'mnt_poseScope':
                # Gets input mesh
                inputMeshPlug = childFn.findPlug('inputMesh', False)
                connections = inputMeshPlug.connectedTo(True, False)

                for i in range(0, len(connections)):
                    node = connections[i].node()

                    if node.hasFn(OpenMaya.MFn.kMesh):
                        inputMeshShape = node
                        inputMeshFn = OpenMaya.MFnMesh(node)
                        break
                # _______________
            # ________________________________________________________________________

                # Creates MPointOnMesh and MMeshIntersector to find opposite faces IDs
                meshIntersector = OpenMaya.MMeshIntersector()
                meshIntersector.create(inputMeshShape, OpenMaya.MMatrix.kIdentity)
                # ____________________________________________________________________
                
                # Gets opposite faces IDs components
                inputFaceComponentsPlug = childFn.findPlug('inputFaceComponents', False)
                inputFaceComponentsListDataHandle  = inputFaceComponentsPlug.asMObject()
                componentsListData = OpenMaya.MFnComponentListData(inputFaceComponentsListDataHandle)

                for i in range(componentsListData.length()):
                    component = componentsListData.get(i)
                    singleIndexedComponent = OpenMaya.MFnSingleIndexedComponent(component)

                    for faceComponent in singleIndexedComponent.getElements():
                        vertices = inputMeshFn.getPolygonVertices(faceComponent)
                        faceCenter = OpenMaya.MVector((0.0, 0.0, 0.0))

                        for vertex in vertices:
                            position = inputMeshFn.getPoint(vertex)
                            faceCenter = faceCenter.__add__(OpenMaya.MVector(position[0] / len(vertices), position[1] / len(vertices), position[2] / len(vertices)))

                        symPoint = OpenMaya.MPoint((-faceCenter[0], faceCenter[1], faceCenter[2]))
                        closestPoint = meshIntersector.getClosestPoint(symPoint)
                        symFace = closestPoint.face
                        facesSingleIndexedComponent.addElement(symFace)

                componentsListData = OpenMaya.MFnComponentListData()
                componentsListObj = componentsListData.create()
                componentsListData.add(facesComponentsObj)
                # __________________________________

                # Creates mnt_poseScope DAG node.
                DGModifier      = OpenMaya.MDGModifier()
                poseScopeDagNodeFn  = OpenMaya.MFnDagNode()
                self.poseScopeDagNodeObj = poseScopeDagNodeFn.create('mnt_poseScope')
                poseScopeNodePath   = OpenMaya.MFnDagNode(self.poseScopeDagNodeObj).getPath().extendToShape()
                poseScopeNode       = OpenMaya.MFnDependencyNode(poseScopeNodePath.node())
                poseScopeNode.findPlug('colorR', False).setDouble(childFn.findPlug('colorG', False).asDouble())
                poseScopeNode.findPlug('colorG', False).setDouble(childFn.findPlug('colorB', False).asDouble())
                poseScopeNode.findPlug('colorB', False).setDouble(childFn.findPlug('colorR', False).asDouble())
                poseScopeNode.findPlug('opacity', False).setFloat(childFn.findPlug('opacity', False).asFloat())
                poseScopeNode.findPlug('inputFaceComponents', False).setMObject(componentsListObj)
                # _______________________________

                # Creates connections.
                DGModifier.connect(inputMeshFn.findPlug('outMesh', False), poseScopeNode.findPlug('inputMesh', False))
                # ____________________

                DGModifier.doIt()
    
        # If an opposite transform node exists (_L_ or _R_), parent the new node to it.
        if '_L_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_L_', '_R_')
        elif '_l_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_l_', '_r_')
        elif 'L_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('L_', 'R_')
        elif 'l_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('l_', 'r_')
        elif '_L' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_L', '_R')
        elif '_l' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_l', '_r')
        elif '_R_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_R_', '_L_')
        elif '_r_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_r_', '_l_')
        elif 'R_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('R_', 'L_')
        elif 'r_' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('r_', 'l_')
        elif '_R' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_R', '_L')
        elif '_r' in MDagPath.__str__():
            oppositeTransformNode = MDagPath.__str__().replace('_r', '_l')
        else:
            oppositeTransformNode = MDagPath.__str__() + "_copy"
        
        try:
            oppositeSel = OpenMaya.MSelectionList()
            oppositeSel.add(oppositeTransformNode)
            oppositeSel.add(OpenMaya.MFnDagNode(self.poseScopeDagNodeObj).getPath().extendToShape())
            oppositeTransformNodeObj    = oppositeSel.getDependNode(0)
            posescopeShapeObj           = oppositeSel.getDependNode(1)
            oppositeTransformDagNode    = OpenMaya.MFnDagNode(oppositeTransformNodeObj)

            for i in range(0, oppositeTransformDagNode.childCount()):
                try:
                    childDNFn = OpenMaya.MFnDependencyNode(oppositeTransformDagNode.child(i))
                    if OpenMaya.MFnDependencyNode(oppositeTransformDagNode.child(i)).typeName == 'mnt_poseScope':
                        OpenMaya.MGlobal.deleteNode(oppositeTransformDagNode.child(i))
                except:
                    pass

            oppositeTransformDagNode.addChild(posescopeShapeObj, 0, False)
            OpenMaya.MGlobal.deleteNode(self.poseScopeDagNodeObj)
        except:
            DGModifier = OpenMaya.MDGModifier()
            DGModifier.renameNode(self.poseScopeDagNodeObj, oppositeTransformNode)
            DGModifier.doIt()
        # _____________________________________________________________________________

        return
# _________________________

# Creates togglePoseScopeShapesVisibility command.
class Mnt_TogglePoseScopeShapesVisibilityCmd(OpenMaya.MPxCommand):
    kPluginCmdName = 'togglePoseScopeShapesVisibility'

    def __init__(self):
        OpenMaya.MPxCommand.__init__(self)

    @staticmethod
    def creator():
        return Mnt_TogglePoseScopeShapesVisibilityCmd()

    def isUndoable(self):
        return True
    
    def doIt(self, args):
        self.redoIt()
    
    def undoIt(self):
        self.redoIt()
        return
    
    def redoIt(self):
        iterator = OpenMaya.MItDag()
        while not iterator.isDone():
            MObj = iterator.currentItem()
            MDnFn = OpenMaya.MFnDependencyNode(MObj)
            
            if MDnFn.typeName == 'transform':
                path = iterator.getPath()
                
                if path.childCount() > 1:
                    zeroPathChildDnFn = OpenMaya.MFnDependencyNode(path.child(0))
                    
                    if zeroPathChildDnFn.typeName == 'mnt_poseScope':
                        visibilityPlug = zeroPathChildDnFn.findPlug('visibility', False)
                        visibilityValue = visibilityPlug.asBool()

                        if visibilityValue == True:
                            visibilityPlug.setBool(False)
                        else:
                            visibilityPlug.setBool(True)                
            iterator.next()
        return
# ________________________________________________

# Creates hideLegacyShapes command.
class Mnt_ToggleLegacyShapesCmd(OpenMaya.MPxCommand):
    kPluginCmdName = 'toggleLegacyShapes'

    stateFlag = '-s'
    stateFlagLong = '-state'

    def __init__(self):
        OpenMaya.MPxCommand.__init__(self)
    
    @staticmethod
    def creator():
        return Mnt_ToggleLegacyShapesCmd()
    
    @staticmethod
    def createSyntax():
        syntax = OpenMaya.MSyntax()
        syntax.addFlag(Mnt_ToggleLegacyShapesCmd.stateFlag, Mnt_ToggleLegacyShapesCmd.stateFlagLong, OpenMaya.MSyntax.kBoolean)
        return syntax

    def isUndoable(self):
        return True

    def doIt(self, args):
        try:
            argdb = OpenMaya.MArgDatabase(self.syntax(), args)
        except:
            self.displayInfo("Error parsing arguments")
            raise
        
        try:
            state = argdb.flagArgumentBool(Mnt_ToggleLegacyShapesCmd.stateFlag, 0)
            self.redoIt(state)
        except:
            self.redoIt()

    def undoIt(self):
        self.redoIt()

    def _null(*args):
        pass

    def redoIt(self, state = _null):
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

                                    if state == True or state == False:
                                        visibilityPlug.setBool(state)
                                    else:
                                        visibilityValue = visibilityPlug.asBool()     
                                        if visibilityValue == True:
                                            visibilityPlug.setBool(False)
                                        else:
                                            visibilityPlug.setBool(True)                        
            iterator.next()
        return
# _________________________________

# Creates deletePoseScope command
class Mnt_DeletePoseScopeCmd(OpenMaya.MPxCommand):
    kPluginCmdName = 'deletePoseScope'
    transformNodesList  = []
    inputComponentsList = []
    inputMeshList       = []

    def __init__(self):
        OpenMaya.MPxCommand.__init__(self)

    @staticmethod
    def creator():
        return Mnt_DeletePoseScopeCmd()

    def isUndoable(self):
        return True
    
    def doIt(self, *args):
        self.redoIt()
        return

    def undoIt(self):
        if len(self.transformNodesList) == 0 and len(self.inputComponentsList) == 0:
            return

        for i in range(len(self.transformNodesList)):
            MSelectionList = OpenMaya.MSelectionList()
            MSelectionList.add(self.transformNodesList[i])
            MSelectionList.add(self.inputMeshList[i])

            MTransformNodeObj       = MSelectionList.getDependNode(0)
            MInputMeshObj           = MSelectionList.getDependNode(1)

            inputMeshDGFn = OpenMaya.MFnDependencyNode(MInputMeshObj)

            # Creates poseScope Node
            poseScopeDagNodeFn  = OpenMaya.MFnDagNode()
            poseScopeDagNodeObj = poseScopeDagNodeFn.create('mnt_poseScope')
            poseScopeNodePath   = OpenMaya.MFnDagNode(poseScopeDagNodeObj).getPath().extendToShape()
            poseScopeNode       = OpenMaya.MFnDependencyNode(poseScopeNodePath.node())
            poseScopeNode.findPlug('colorR', False).setDouble(self.color[i][0])
            poseScopeNode.findPlug('colorG', False).setDouble(self.color[i][1])
            poseScopeNode.findPlug('colorB', False).setDouble(self.color[i][2])
            poseScopeNode.findPlug('opacity', False).setFloat(self.opacity[i])
            poseScopeNode.findPlug('hilightOpacity', False).setFloat(self.hilightOpacity[i])
            poseScopeNode.findPlug('inputFaceComponents', False).setMObject(self.inputComponentsList[i])
            # ______________________

            # Parents poseScope shape to transformNode
            transformDagNode = OpenMaya.MFnDagNode(MTransformNodeObj)
            transformDagNode.addChild(poseScopeNodePath.node(), 0, False)
            OpenMaya.MGlobal.deleteNode(poseScopeDagNodeObj)
            # ________________________________________

            # Creates node connections
            DGModifier = OpenMaya.MDGModifier()
            DGModifier.connect(inputMeshDGFn.findPlug('outMesh', False), poseScopeNode.findPlug('inputMesh',False))
            DGModifier.doIt()
            # ________________________

        return
    
    def redoIt(self):
        self.transformNodesList     = []
        self.inputComponentsList    = []
        self.inputMeshList          = []
        self.color                  = []
        self.opacity                = []
        self.hilightOpacity         = []

        MSelectionList = OpenMaya.MGlobal.getActiveSelectionList()

        if MSelectionList.length() == 0:
            OpenMaya.MGlobal.displayError('Please select a transform node first. If it has a poseScope shape, it will be deleted.' )
            return

        for i in range(0, MSelectionList.length()):
            MObj = MSelectionList.getDependNode(i)
            MDagPath = OpenMaya.MDagPath.getAPathTo(MObj)

            for j in range(MDagPath.childCount()):
                try:
                    child = MDagPath.child(j)
                except:
                    continue

                childDGFn = OpenMaya.MFnDependencyNode(child)

                if childDGFn.typeName == 'mnt_poseScope':
                    inputComponentsPlug = childDGFn.findPlug('inputFaceComponents', False)
                    self.color.append((childDGFn.findPlug('colorR', False).asDouble(), childDGFn.findPlug('colorG', False).asDouble(), childDGFn.findPlug('colorB', False).asDouble()))
                    self.opacity.append(childDGFn.findPlug('opacity', False).asFloat())
                    '''self.hilightOpacity.append(childDGFn.findPlug('hilightOpacity', False).asFloat())'''

                    self.inputComponentsList.append(inputComponentsPlug.asMObject())
                    
                    connections = inputComponentsPlug.connectedTo(True, False)
                                       
                    inputMeshPlug = childDGFn.findPlug('inputMesh', False)
                    connections = inputMeshPlug.connectedTo(True, False)

                    for plug in connections:
                        node = plug.node()

                        if node.hasFn(OpenMaya.MFn.kMesh):
                            self.inputMeshList.append(node)

                    self.transformNodesList.append(str(MDagPath))
                    OpenMaya.MGlobal.deleteNode(child)
        return 
# _______________________________

# Creates editPoseScopeComponents command
class Mnt_editPoseScopeComponentsCmd(OpenMaya.MPxCommand):
    kPluginCmdName = 'editPoseScopeComponents'

    def __init__(self):
        OpenMaya.MPxCommand.__init__(self)

    @staticmethod
    def creator():
        return Mnt_editPoseScopeComponentsCmd()

    def isUndoable(self):
        return True

    def doIt(self, args):
        self.redoIt()
        return

    def redoIt(self):
        MSelectionList  = OpenMaya.MSelectionList()
        MActiveList     = OpenMaya.MGlobal.getActiveSelectionList()

        if MActiveList.length() == 0:
            OpenMaya.MGlobal.displayError('Please select a transform node first. If it has a poseScope shape, its face components will be selected for further editing.')
            return

        MObj            = MActiveList.getDependNode(0)

        if OpenMaya.MFnDependencyNode(MObj).typeName != 'transform':
            return

        MDagPath= OpenMaya.MDagPath.getAPathTo(MObj)

        for i in range(MDagPath.childCount()):
            child = MDagPath.child(i)
            childDNFn = OpenMaya.MFnDependencyNode(child)
                
            if childDNFn.typeName == 'mnt_poseScope':
                inputFaceComponents = childDNFn.findPlug('inputFaceComponents', False).asMObject()
                break
            
        MposeScopeMeshObj   = self.get_poseScopeMesh()

        try:
            componentListData       = OpenMaya.MFnComponentListData(inputFaceComponents)
        except:
            return

        for i in range(0, componentListData.length()):
            MSelectionList.add((OpenMaya.MDagPath.getAPathTo(MposeScopeMeshObj), componentListData.get(i)))

        MSelectionList.add(OpenMaya.MDagPath.getAPathTo(MObj))

        OpenMaya.MGlobal.setComponentSelectionMask(OpenMaya.MSelectionMask.kSelectMeshFaces)
        OpenMaya.MGlobal.setSelectionMode(OpenMaya.MGlobal.kSelectComponentMode)
        OpenMaya.MGlobal.setHiliteList(MSelectionList)
        OpenMaya.MGlobal.setActiveSelectionList(MSelectionList)
    
    def get_poseScopeMesh(self):
        MselectionList  = OpenMaya.MGlobal.getActiveSelectionList()
        MObj            = MselectionList.getDependNode(0)
        MObjDNFn        = OpenMaya.MFnDependencyNode(MObj)
        poseScopeNode   = None
        
        if MObjDNFn.typeName == 'transform':
            MdagNode = OpenMaya.MFnDagNode(MObj)

            for i in range(0, MdagNode.childCount()):
                if OpenMaya.MFnDependencyNode(MdagNode.child(i)).typeName == 'mnt_poseScope':
                    poseScopeNode = MdagNode.child(i)
                    break
        
        if not poseScopeNode:
             return

        inputMeshPlug = OpenMaya.MFnDependencyNode(poseScopeNode).findPlug('inputMesh', False)
        connections = inputMeshPlug.connectedTo(True, False)

        for i in range(0, len(connections)):
            node = connections[i].node()

            if node.apiType() == OpenMaya.MFn.kMesh:
                return node
# _____________________________________________

# Creates transfertPoseScopes command
class Mnt_transfertPoseScopesCmd(OpenMaya.MPxCommand):
    kPluginCmdName = 'transfertPoseScopes'

    def __init__(self):
        OpenMaya.MPxCommand.__init__(self)
    
    @staticmethod
    def creator():
        return Mnt_transfertPoseScopesCmd()
    
    def isUndoable(self):
        return True

    def doIt(self, *args):
        self.redoIt()
        return 
    
    def undoIt(self, *args):
        OpenMaya.MGlobal.displayWarning('This command is not undoable !')
        return
    
    def redoIt(self, * args):
        MSelectionList  = OpenMaya.MGlobal.getActiveSelectionList()
        sourceMeshShape = None
        destMeshShape   = None
        sComponentList  = []
        dComponentList  = None

        if MSelectionList.length() != 2:
            OpenMaya.MGlobal.displayError('Not enough objects selected. You need to select a source mesh and a destination mesh to use this command !')
            return

        for i in range(MSelectionList.length()):
            MObj = MSelectionList.getDependNode(i)
            MPath = OpenMaya.MDagPath.getAPathTo(MObj)
            MShape = MPath.extendToShape()
            
            if MShape.apiType() != OpenMaya.MFn.kMesh:
                OpenMaya.MGlobal.displayError('One of the selected objects is not a polySurface. Please check your selection !')
                return
            else:
                if i == 0:
                    sourceMeshShape = MShape.node()
                else:
                    destMeshShape = MShape.node()

        OpenMaya.MGlobal.displayInfo('Transferring poseScopes...')
        
        sourceMeshShapeFn   = OpenMaya.MFnDependencyNode(sourceMeshShape)
        destMeshShapeFn     = OpenMaya.MFnDependencyNode(destMeshShape)
        sOutMeshPlug        = sourceMeshShapeFn.findPlug('outMesh', False)
        dOutMeshPlug        = destMeshShapeFn.findPlug('outMesh', False)
        connections         = sOutMeshPlug.connectedTo(False, True)
        dMeshFn             = OpenMaya.MFnMesh(destMeshShape)
        DGModifier          = OpenMaya.MDGModifier()

        # Creates MPointOnMesh and MMeshIntersector to find opposite faces IDs
        meshIntersector = OpenMaya.MMeshIntersector()
        meshIntersector.create(sourceMeshShape, OpenMaya.MMatrix.kIdentity)
        # ____________________________________________________________________

        for i in range(0, len(connections)):
            node = connections[i].node()
            nodeFn = OpenMaya.MFnDependencyNode(node)

            if nodeFn.typeName == 'mnt_poseScope':
                # Deconnects poseScopes from source polySurface and reconnects them to the new one
                psInputMeshPlug = nodeFn.findPlug('inputMesh', False)
                DGModifier.disconnect(sOutMeshPlug, psInputMeshPlug)
                DGModifier.connect(dOutMeshPlug, psInputMeshPlug)
                DGModifier.doIt()
                # ________________________________________________________________________________

                sComponentList = []
                
                sInputFaceComponentsPlug = nodeFn.findPlug('inputFaceComponents', False)
                componentsListData = OpenMaya.MFnComponentListData(sInputFaceComponentsPlug.asMObject())
                
                for i in range(componentsListData.length()):
                    singleIndexedComponent = OpenMaya.MFnSingleIndexedComponent(componentsListData.get(i))

                    for element in singleIndexedComponent.getElements():
                        sComponentList.append(element)
                
                dComponentList  = []

                for i in range(dMeshFn.numPolygons):
                    vertices = dMeshFn.getPolygonVertices(i)
                    faceCenter = OpenMaya.MVector((0.0, 0.0, 0.0))

                    for vertex in vertices:
                        position = dMeshFn.getPoint(vertex)
                        faceCenter = faceCenter.__add__(OpenMaya.MVector(position[0] / len(vertices), position[1] / len(vertices), position[2] / len(vertices)))
                                    
                    closestPoint = meshIntersector.getClosestPoint(OpenMaya.MPoint(faceCenter), 0.1)
                    dFaceID = closestPoint.face
                                
                    if dFaceID in sComponentList:
                        dComponentList.append(i)
                                
                dSingleIndexedComponent = OpenMaya.MFnSingleIndexedComponent()
                dComponentsObj = dSingleIndexedComponent.create(OpenMaya.MFn.kMeshPolygonComponent)
                dSingleIndexedComponent.addElements(dComponentList)

                dComponentsListData = OpenMaya.MFnComponentListData()
                dComponentsListObj = dComponentsListData.create()
                dComponentsListData.add(dComponentsObj)

                sInputFaceComponentsPlug.setMObject(dComponentsListObj)

        OpenMaya.MGlobal.displayInfo('Posescopes transferred.')# J'ai encore un souci de mise à jour, on dirait que le callback de la shape a un problèmre.
        return
# ___________________________________

def initializePlugin(obj):
    plugin = OpenMaya.MFnPlugin(obj, 'Florian Delarque', '1.5', 'Any')
    try:
        plugin.registerShape(Mnt_poseScopeNode.kPluginNodeName, Mnt_poseScopeNode.id, Mnt_poseScopeNode.creator, Mnt_poseScopeNode.initialize, Mnt_poseScopeNodeUI.creator, Mnt_poseScopeNode.drawDbClassification)
    except:
        OpenMaya.MGlobal.displayError('Failed to register node\n')
        raise

    try:
        OpenMayaRender.MDrawRegistry.registerSubSceneOverrideCreator(Mnt_poseScopeNode.drawDbClassification, Mnt_poseScopeNode.drawRegistrantId, Mnt_poseScopeSubSceneOverride.creator)
        #OpenMayaRender.MDrawRegistry.registerDrawOverrideCreator(Mnt_poseScopeNode.drawDbClassification, Mnt_poseScopeNode.drawRegistrantId, Mnt_poseScopeNodeDrawOverride.creator)
    except:
        OpenMaya.MGlobal.displayError('Failed to register DrawOverride\n')
        raise
    
    try:
        plugin.registerCommand(Mnt_CreatePoseScopeShapeCmd.kPluginCmdName, Mnt_CreatePoseScopeShapeCmd.creator)
        plugin.registerCommand(Mnt_mirrorPoseScopeCmd.kPluginCmdName, Mnt_mirrorPoseScopeCmd.creator)
        plugin.registerCommand(Mnt_TogglePoseScopeShapesVisibilityCmd.kPluginCmdName, Mnt_TogglePoseScopeShapesVisibilityCmd.creator)
        plugin.registerCommand(Mnt_ToggleLegacyShapesCmd.kPluginCmdName, Mnt_ToggleLegacyShapesCmd.creator, Mnt_ToggleLegacyShapesCmd.createSyntax)
        plugin.registerCommand(Mnt_DeletePoseScopeCmd.kPluginCmdName, Mnt_DeletePoseScopeCmd.creator)
        plugin.registerCommand(Mnt_editPoseScopeComponentsCmd.kPluginCmdName, Mnt_editPoseScopeComponentsCmd.creator)
        plugin.registerCommand(Mnt_transfertPoseScopesCmd.kPluginCmdName, Mnt_transfertPoseScopesCmd.creator)
    except:
        OpenMaya.MGlobal.displayError('Failed to register poseScope commands.\n')

def uninitializePlugin(obj):
    plugin = OpenMaya.MFnPlugin(obj)
 
    try:
        plugin.deregisterNode(Mnt_poseScopeNode.id)
    except:
        OpenMaya.MGlobal.displayError("Failed to deregister node\n")
        pass

    try:
        OpenMayaRender.MDrawRegistry.deregisterSubSceneOverrideCreator(Mnt_poseScopeNode.drawDbClassification, Mnt_poseScopeNode.drawRegistrantId)
        #OpenMayaRender.MDrawRegistry.deregisterDrawOverrideCreator(Mnt_poseScopeNode.drawDbClassification, Mnt_poseScopeNode.drawRegistrantId)
    except:
        OpenMaya.MGlobal.displayError('Failed to deregister DrawOverride\n')
        pass 

    try:
        plugin.deregisterCommand(Mnt_CreatePoseScopeShapeCmd.kPluginCmdName)
        plugin.deregisterCommand(Mnt_mirrorPoseScopeCmd.kPluginCmdName)
        plugin.deregisterCommand(Mnt_TogglePoseScopeShapesVisibilityCmd.kPluginCmdName)
        plugin.deregisterCommand(Mnt_ToggleLegacyShapesCmd.kPluginCmdName)
        plugin.deregisterCommand(Mnt_DeletePoseScopeCmd.kPluginCmdName)
        plugin.deregisterCommand(Mnt_editPoseScopeComponentsCmd.kPluginCmdName)
        plugin.deregisterCommand(Mnt_transfertPoseScopesCmd.kPluginCmdName)
    except:
        OpenMaya.MGlobal.displayError('Failed to deregister poseScope command.\n')