import maya.cmds as cmds
import maya.api.OpenMaya as OpenMaya

from functools import partial

class Mnt_vpIconBar():
    def __init__(self):
        self.iconPath           = cmds.getModulePath(moduleName = 'mnt_poseScope') + '/icons/mnt_VPIconbar/'
        self.selectCallback     = None
        self.newSceneCallBack   = None
        self.removeObjCallback  = None
        self.leadColor_ORIG     = cmds.displayRGBColor('lead', q = True)
        self.hiliteColor_ORIG   = cmds.displayRGBColor('hilite', q = True)

    def clear_mntVPIconBar(self):
        try:
            cmds.deleteUI('mnt_vp_ctls_modelPanel1')
            cmds.deleteUI('mnt_vp_ctls_modelPanel2')
            cmds.deleteUI('mnt_vp_ctls_modelPanel3')
            cmds.deleteUI('mnt_vp_ctls_modelPanel4')
        except:
            pass
            
        for i in range(0, 4):
            try:
                cmds.deleteUI('mnt_vp_separator')
            except:
                pass
        return

    def getIconBar(self, panel = None):
        ctl = cmds.modelEditor(panel, q = True, ctl = True)
        form = cmds.control(ctl, q = True, parent = True)
        kids = cmds.layout(form, q = True, ca = True)
        icb = '%s|modelEditorIconBar' % form

        if not cmds.control(icb, ex = True):
            
            # 2019 has a slightly different location of its icon bars,
            # so make another attempt
            form2 = cmds.layout(form, q = True, parent = True)
            icb = '%s|modelEditorIconBar' % form2
            
            if not cmds.control(icb, ex = True):
                return None
                
        kids = cmds.layout(icb, q = True, ca = True)
        
        if kids and 'flowLayout' in kids[0]:
            return panel, kids[0]
        
        return None

    def setup_icon_bar(self, iconbar, panel, uip):
        # check if the controls are already here
        kids = cmds.layout(iconbar[1], q = True, ca = True)
        btn_lyt = 'mnt_vp_ctls_%s' % panel
        
        '''if not kids or btn_lyt in kids:
            return'''
            
        # Add separator icon
        melcmd = '''modelPanelBarToggleButtonCallback("%s", %d)''' % (iconbar[1], len(kids))
        cmds.iconTextButton('mnt_vp_separator', width = 9, sourceType = 'mel', command = melcmd,
                        i1 = 'ShortOpenBar.png', p = iconbar[1])            

        # Add form with our buttons
        ctlform = cmds.formLayout(btn_lyt, p = iconbar[1])

        # start/stop
        bt1 = cmds.iconTextCheckBox('mnt_vp_togglePoseMode_%s' % panel, w = 18, h = 18,
                                i = (self.iconPath + 'mnt_poseTool.png'),
                                ann = 'Activates Pose mode',
                                v = False,
                                onCommand = 'import mnt_poseTool as mnt_poseTool\nimportlib.reload(mnt_poseTool)\nposeTool = mnt_poseTool.mnt_DynSelection()',
                                offCommand = 'poseTool.__del__()',
                                p = ctlform)
                                
        '''bt2 = cmds.iconTextCheckBox('mnt_vp_togglePolyGroups_%s' % panel, w = 18, h = 18, en = True,
                                i = (self.iconPath + 'mnt_polyGroupsToggle.png'),
                                ann = 'Displays polygroups',
                                onCommand = partial(self.displayPolyGroupsOn),
                                offCommand = partial(self.displayPolyGroupsOff),
                                p = ctlform)'''
                                
        cmds.formLayout(ctlform, e = True,
                    af = [(bt1, 'top', 0)])
        ''',ac = [(bt2, 'left', 1, bt1)])  '''                          

        return

    def add_ctls_to_all_panels(self):
        self.clear_mntVPIconBar()
        """List all panels and setup their icon bar.
        """
        uip = cmds.setParent(q = True)
        panel_list = cmds.getPanel(type = 'modelPanel')
        
        for panel in panel_list:
            iconbar = self.getIconBar(panel)
            self.setup_icon_bar(iconbar, panel, uip)

    def get_mnt_vpButtons(self, *args):
        uip = cmds.setParent(q = True)
        panel_list = cmds.getPanel(type = 'modelPanel')
        layouts_kids = []

        for panel in panel_list:
            iconbar = self.getIconBar(panel)
            kids = cmds.layout(iconbar[1], q = True, ca = True)
            btn_lyt = 'mnt_vp_ctls_%s' % panel
            
            for kid in kids:
                if btn_lyt in kid:
                    layout_kids = cmds.formLayout(kid, q = True, ca  = True)

                    for btn in layout_kids:
                        if 'mnt_vp_togglePolyGroups_%s' % panel in btn or 'mnt_vp_togglePoseMode_%s' % panel in btn:
                            layouts_kids.append(btn)

        return layouts_kids

    def createPolyGroupsNode(self, inputMesh, *args):
        DGModifier              = OpenMaya.MDGModifier()
        polyGroupsDagNodeFn     = OpenMaya.MFnDagNode()
        polyGroupsDagNodeObj   = polyGroupsDagNodeFn.create('mnt_polyGroups')
        polyGroupsDnFn = OpenMaya.MFnDependencyNode(polyGroupsDagNodeObj)
        polyGroupsDnFn.setName('mnt_polyGroupsDisplay_' + inputMesh)

        polyGroupsShapePath     = OpenMaya.MFnDagNode(polyGroupsDagNodeObj).getPath().extendToShape()
        polyGroupsShapeNode     = polyGroupsShapePath.node()
        polyGroupsShapeDnFn     = OpenMaya.MFnDependencyNode(polyGroupsShapeNode)
        polyGroupsShapeDnFn.setName('mnt_polyGroupsDisplay_' + inputMesh + 'Shape')
        DGModifier.doIt()

        return polyGroupsShapeNode, polyGroupsDagNodeObj

    def selectCallbackFn(self, *args):
        currentPanel        = cmds.getPanel(withFocus = True)
        selected_kMeshes    = []

        # Adds hilited Objects
        MHiliteList = OpenMaya.MGlobal.getHiliteList()
        
        for i in range(0, MHiliteList.length()):
            HiliteObj = MHiliteList.getDependNode(i)
            selected_kMeshes.append(HiliteObj)
        # ____________________

        # Adds selected objects
        MActiveSelectionList = OpenMaya.MGlobal.getActiveSelectionList()

        for i in range(0, MActiveSelectionList.length()):
            try:
                nodePath = MActiveSelectionList.getDagPath(i)
            except:
                continue

            node = MActiveSelectionList.getDagPath(i).node()

            if node.hasFn(OpenMaya.MFn.kMesh):
                transformNode = nodePath.transform()
                selected_kMeshes.append(transformNode)

            else:
                transformNode = node

                try:
                    nodeShape = OpenMaya.MDagPath().getAPathTo(transformNode).extendToShape().node()
                except:
                    continue
                
                if nodeShape.hasFn(OpenMaya.MFn.kMesh):
                    selected_kMeshes.append(transformNode)
                else:
                    pass
        # ____________________

        MItDAG  = OpenMaya.MItDag()

        while not MItDAG.isDone():
            node = MItDAG.currentItem()

            if node.hasFn(OpenMaya.MFn.kTransform):
                nodePath    = MItDAG.getPath()
                nodeTrsName = str(nodePath)
                
                if node in selected_kMeshes:
                    # Here I creates mnt_polyGroups nodes and connect them to their kMeshes
                    nodeShape   = MItDAG.getPath().extendToShape(0).node()
                    nodeDAGFn   = OpenMaya.MFnDagNode(node)
                    nodeDnFn    = OpenMaya.MFnDependencyNode(nodeShape)
                    childCount  = nodePath.childCount()
                    
                    hasPolygroupsNode =self.hasPolyGroupsNode(node)

                    '''if cmds.objExists('mnt_polyGroupsDisplay_' + nodeTrsName + 'Shape') == False:'''

                    if hasPolygroupsNode == False:      
                        # Cleanup existing polyGroups nodes when duplicate a polygonal mesh.
                        try:
                            for i in range(0, childCount):
                                shape = nodePath.child(i)
                                shapeDnFn = OpenMaya.MFnDependencyNode(shape)

                                if shapeDnFn.typeName == 'mnt_polyGroups':
                                    OpenMaya.MGlobal.deleteNode(shape)
                        except:
                            pass
                        # __________________________________________________________________ 
        
                        # If selected mesh has no face sets, the polyGroups node isn't created.
                        if self.hasFaceSets(nodePath) == True:
                            polyGroupsNode = self.createPolyGroupsNode(nodeTrsName)
                            polyGroupsNodeDnFn = OpenMaya.MFnDependencyNode(polyGroupsNode[0])              
                            polyGroupsNodeDnFn.userNode().displayToggle = True

                            nodeDAGFn.addChild(polyGroupsNode[0])
                            OpenMaya.MGlobal.deleteNode(polyGroupsNode[1])
                        
                            try:
                                DGModifier = OpenMaya.MDGModifier()
                                DGModifier.connect(nodeDnFn.findPlug('outMesh', False), polyGroupsNodeDnFn.findPlug('inputMesh', False))  
                                '''DGModifier.connect(nodeDnFn.findPlug('worldMatrix', False).elementByLogicalIndex(0),\
                                                polyGroupsNodeDnFn.findPlug('inputMatrix', False))'''
                                
                                DGModifier.doIt()
                            except:
                                pass
                        # _____________________________________________________________________
                        
                    else:
                        try:
                            childCount = nodePath.childCount()

                            for i in range(0, childCount):
                                shape = nodePath.child(i)
                                shapeDnFn = OpenMaya.MFnDependencyNode(shape)

                                if shapeDnFn.typeName == 'mnt_polyGroups':
                                    userNode = shapeDnFn.userNode()
                                    userNode.displayToggle = True
                                    break
                        except:
                            pass

                    if cmds.getPanel(typeOf = currentPanel) == 'modelPanel':
                        try:
                            cmds.isolateSelect(currentPanel, addDagObject = 'mnt_polyGroupsDisplay_' + nodeTrsName + 'Shape')
                        except:
                            pass
                    # _____________________________________________________________________

                else:
                    try:
                        childCount = nodePath.childCount()

                        for i in range(0, childCount):
                            shape = nodePath.child(i)
                            shapeDnFn = OpenMaya.MFnDependencyNode(shape)

                            if shapeDnFn.typeName == 'mnt_polyGroups':

                                if i == 0:
                                    OpenMaya.MGlobal.deleteNode(shape)
                                else:
                                    userNode = shapeDnFn.userNode()
                                    userNode.displayToggle = False
                                    break

                                userNode = shapeDnFn.userNode()
                                userNode.displayToggle = False
                                break
                    except:
                        pass

            MItDAG.next()

        cmds.cleanupSoloPolyGroupNodes()    
        return

    def selectCallbackFn2(self, *args):
        currentPanel        = cmds.getPanel(withFocus = True)
        selected_kMeshes    = []

        # Adds hilited Objects
        MHiliteList = OpenMaya.MGlobal.getHiliteList()
        
        for i in range(0, MHiliteList.length()):
            HiliteObj = MHiliteList.getDependNode(i)
            selected_kMeshes.append(HiliteObj)
        # ____________________

        # Adds selected objects
        MActiveSelectionList = OpenMaya.MGlobal.getActiveSelectionList()

        for i in range(0, MActiveSelectionList.length()):
            try:
                nodePath = MActiveSelectionList.getDagPath(i)
            except:
                continue

            node = MActiveSelectionList.getDagPath(i).node()

            if node.hasFn(OpenMaya.MFn.kMesh):
                transformNode = nodePath.transform()
                selected_kMeshes.append(transformNode)

            else:
                transformNode = node

                try:
                    nodeShape = OpenMaya.MDagPath().getAPathTo(transformNode).extendToShape().node()
                except:
                    continue
                
                if nodeShape.hasFn(OpenMaya.MFn.kMesh):
                    selected_kMeshes.append(transformNode)
                else:
                    pass
        # ____________________
                
        for node in selected_kMeshes:
            nodePath    = OpenMaya.MDagPath().getAPathTo(node)
            nodeTrsName = str(nodePath)
            nodeShape   = OpenMaya.MDagPath().getAPathTo(node).extendToShape(0).node()
            nodeDAGFn   = OpenMaya.MFnDagNode(node)
            nodeDnFn    = OpenMaya.MFnDependencyNode(nodeShape)
            childCount  = nodePath.childCount()
            
            hasPolygroupsNode =self.hasPolyGroupsNode(node)

            if hasPolygroupsNode == False:  
                # Cleanup existing polyGroups nodes when duplicate a polygonal mesh.
                try:
                    for i in range(0, childCount):
                        shape = nodePath.child(i)
                        shapeDnFn = OpenMaya.MFnDependencyNode(shape)

                        if shapeDnFn.typeName == 'mnt_polyGroups':
                            OpenMaya.MGlobal.deleteNode(shape)
                except:
                    pass
                # __________________________________________________________________

                # If selected mesh has no face sets, the polyGroups node isn't created.
                if self.hasFaceSets(nodePath) == True:
                    polyGroupsNode = self.createPolyGroupsNode(nodeTrsName)
                    polyGroupsNodeDnFn = OpenMaya.MFnDependencyNode(polyGroupsNode[0])              
                    polyGroupsNodeDnFn.userNode().displayToggle = True
                    nodeDAGFn.addChild(polyGroupsNode[0])
                    OpenMaya.MGlobal.deleteNode(polyGroupsNode[1])
                
                    try:
                        DGModifier = OpenMaya.MDGModifier()
                        DGModifier.connect(nodeDnFn.findPlug('outMesh', False), polyGroupsNodeDnFn.findPlug('inputMesh', False))  
                        '''DGModifier.connect(nodeDnFn.findPlug('worldMatrix', False).elementByLogicalIndex(0),\
                                        polyGroupsNodeDnFn.findPlug('inputMatrix', False))'''
                        
                        DGModifier.doIt()
                    except:
                        pass
                # _____________________________________________________________________

        MItDAG  = OpenMaya.MItDag()

        while not MItDAG.isDone():
            node = MItDAG.currentItem()
            nodeDAGFn = OpenMaya.MFnDagNode(node)
            nodeDnFn = OpenMaya.MFnDependencyNode(node)
            userNode = nodeDnFn.userNode()
            
            if nodeDnFn.typeName == 'mnt_polyGroups':
                parentCount = nodeDAGFn.parentCount()

                hasParentSelected = False

                for i in range(0, parentCount):
                    if nodeDAGFn.parent(i) in selected_kMeshes:
                        hasParentSelected = True
                        userNode.selectedParentPath = OpenMaya.MDagPath().getAPathTo(nodeDAGFn.parent(0))
                        try:
                            userNode.nodePath = OpenMaya.MDagPath().getAPathTo(nodeDAGFn.parent(0)).extendToShape(0)
                        except:
                            pass
                        break

                if hasParentSelected == True:
                    userNode.displayToggle = True
                    # Adds mnt_polyGroups node to isolated set
                    if cmds.getPanel(typeOf = currentPanel) == 'modelPanel':
                        try:
                            cmds.isolateSelect(currentPanel, addDagObject = nodeDnFn.name())
                        except:
                            pass
                    # ________________________________________
                else:
                    userNode.displayToggle = False

            MItDAG.next()

        cmds.cleanupSoloPolyGroupNodes()    
        return
      
    def hasPolyGroupsNode(self, node, *args):
        nodePath = OpenMaya.MDagPath().getAPathTo(node)

        for i in range(0, nodePath.childCount()):
            shape = nodePath.child(i)
            DnFn = OpenMaya.MFnDependencyNode(shape)

            if DnFn.typeName == 'mnt_polyGroups':
                result = cmds.ls(DnFn.name())
                
                if len(result) > 1:
                    return False
                else:
                    return True 

        return False
    
    def displayPolyGroupsOn(self, *args):        
        selection   = cmds.ls(sl = True)
        panel_list  = cmds.getPanel(type = 'modelPanel')
        
        for panel in panel_list:
            '''cmds.modelEditor(panel, e = True, sel = False)'''
            cmds.modelEditor(panel, e = True, wireframeOnShaded = True)

            iconBar = self.getIconBar(panel)
            
            layoutName = cmds.flowLayout(iconBar[1], q = True, fpn = True)
            kids = cmds.flowLayout(layoutName, q = True, ca = True)

            for kid in kids:
                if 'formLayout' in kid:
                    formLayoutName = cmds.formLayout(kid, q = True, fpn = True)
                    formLayoutKids = cmds.formLayout(formLayoutName, q = True, ca = True)
                        
                    for control in formLayoutKids:
                        if 'WireframeOnShadedBtn' in control:
                            cmds.control(formLayoutName + '|' + control, e= True, en = False)

            buttons     = self.get_mnt_vpButtons()

            for btn in buttons:
                if 'mnt_vp_togglePolyGroups_%s' % panel in btn:
                    cmds.iconTextCheckBox(btn, e = True, v = True)

        cmds.select(cl = True)

        cmds.displayRGBColor('hilite', 0.054, 0.03, 0.35, 0.75)
        cmds.displayRGBColor('lead', 0.263, 1.0, 0.639, 0.05)

        self.selectCallback     = OpenMaya.MEventMessage.addEventCallback('SelectionChanged', self.selectCallbackFn2)
        self.newSceneCallBack   = OpenMaya.MEventMessage.addEventCallback('PreFileNewOrOpened', self.displayPolyGroupsOff)

        cmds.select(selection, r = True)

        return
    
    def displayPolyGroupsOff(self, *args):
        panel_list = cmds.getPanel(type = 'modelPanel')
        
        for panel in panel_list:
            '''cmds.modelEditor(panel, e = True, sel = True)'''
            cmds.modelEditor(panel, e = True, wireframeOnShaded = False)

            iconBar = self.getIconBar(panel)
            
            layoutName = cmds.flowLayout(iconBar[1], q = True, fpn = True)
            kids = cmds.flowLayout(layoutName, q = True, ca = True)

            for kid in kids:
                if 'formLayout' in kid:
                    formLayoutName = cmds.formLayout(kid, q = True, fpn = True)
                    formLayoutKids = cmds.formLayout(formLayoutName, q = True, ca = True)
                        
                    for control in formLayoutKids:
                        if 'WireframeOnShadedBtn' in control:
                            cmds.control(formLayoutName + '|' + control, e= True, en = True)

            buttons = self.get_mnt_vpButtons()

            for btn in buttons:
                if 'mnt_vp_togglePolyGroups_%s' % panel in btn:
                    cmds.iconTextCheckBox(btn, e = True, v = False)

        cmds.displayRGBColor('hilite', self.hiliteColor_ORIG[0], self.hiliteColor_ORIG[1], self.hiliteColor_ORIG[2], 1.0)
        cmds.displayRGBColor('lead', self.leadColor_ORIG[0], self.leadColor_ORIG[1], self.leadColor_ORIG[2], 1.0)

        # This exception prevents from an error message stating that the callback are None type.
        try:    
            OpenMaya.MMessage.removeCallback(self.selectCallback)
            OpenMaya.MMessage.removeCallback(self.newSceneCallBack)
        except:
            pass
        # ______________________________________________________________________________________        

        MItDAG = OpenMaya.MItDag()

        while not MItDAG.isDone():
            node = MItDAG.currentItem()
            nodeDnFn = OpenMaya.MFnDependencyNode(node)

            if nodeDnFn.typeName == 'mnt_polyGroups':    
                userNode = nodeDnFn.userNode()
                userNode.displayToggle = False
                
            MItDAG.next()
        
        return

    def hasFaceSets(self, nodePath, *args):
        selectionList   = OpenMaya.MSelectionList()
        shapeNode       = nodePath.extendToShape(0).node()
        
        try:
            shapeMeshFn     = OpenMaya.MFnMesh(shapeNode)
        except:
            return
        
        facesList       = list(range(0, shapeMeshFn.numPolygons))

        singleIndexedComponent  = OpenMaya.MFnSingleIndexedComponent()
        componentObj            = singleIndexedComponent.create(OpenMaya.MFn.kMeshPolygonComponent)
        singleIndexedComponent.addElements(facesList)

        selectionList.add((nodePath, componentObj))

        sets = OpenMaya.MGlobal.getAssociatedSets(selectionList)

        for set in sets:
            setFn = OpenMaya.MFnSet(set)

            if setFn.restriction() == OpenMaya.MFnSet.kFacetsOnly:
                return True
        
        return False

    '''def installRemoveCallback(self, *args):
        self.removeObjCallback  = OpenMaya.MDGMessage.addNodeRemovedCallback(self.removePGNodeCallbackFn, 'mesh')

    def removePGNodeCallbackFn(self, *args):
        sel = cmds.ls(sl = True)
        
        for mesh in sel:
            if cmds.objExists('mnt_polyGroupsDisplay_' + mesh) == True:
                MSelectionList = OpenMaya.MSelectionList()
                MSelectionList.add('mnt_polyGroupsDisplay_' + mesh)
                path        = MSelectionList.getDagPath(0)
                
                try:
                    shapeObj    = path.extendToShape(0).node()
                    shapeNode   = OpenMaya.MFnDependencyNode(shapeObj).userNode()
                    shapeNode.displayToggle = False
                    cmds.delete(str(path))
                except:
                    pass'''