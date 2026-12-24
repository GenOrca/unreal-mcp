import unreal
from UnrealMCPython.tests.base import MCPTestCase, TEST_ROOT

_BP_NAME = "MCP_TestBlueprint"
_BP_PATH = f"{TEST_ROOT}/{_BP_NAME}"


class TestBlueprintActions(MCPTestCase):

    def setUp(self):
        self._bp_path = None
        self.ensure_test_dir()
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        factory = unreal.BlueprintFactory()
        factory.set_editor_property('parent_class', unreal.Actor)
        bp = tools.create_asset(_BP_NAME, TEST_ROOT, unreal.Blueprint, factory)
        if bp:
            self._bp_path = _BP_PATH
            unreal.EditorAssetLibrary.save_loaded_asset(bp)

    def tearDown(self):
        if self._bp_path:
            self.delete_asset(self._bp_path)

    def _skip_if_no_bp(self):
        if not self._bp_path:
            self.skipTest("Blueprint not created in setUp")

    # ── read ──────────────────────────────────────────────────────────────────

    def test_get_graph_info(self):
        self._skip_if_no_bp()
        r = self.call("blueprint_actions", "ue_get_blueprint_graph_info",
                      asset_path=self._bp_path)
        self.assertSuccess(r)
        self.assertIn("nodes", r)

    def test_list_callable_functions(self):
        self._skip_if_no_bp()
        r = self.call("blueprint_actions", "ue_list_callable_functions",
                      asset_path=self._bp_path)
        self.assertSuccess(r)

    def test_list_blueprint_variables(self):
        self._skip_if_no_bp()
        r = self.call("blueprint_actions", "ue_list_blueprint_variables",
                      asset_path=self._bp_path)
        self.assertSuccess(r)

    def test_list_blueprint_components(self):
        self._skip_if_no_bp()
        r = self.call("blueprint_actions", "ue_list_blueprint_components",
                      asset_path=self._bp_path)
        self.assertSuccess(r)

    # ── write ─────────────────────────────────────────────────────────────────

    def test_add_node_and_compile(self):
        self._skip_if_no_bp()
        # K2_GetActorLocation lives in Actor, which is the parent class;
        # no "target" needed — the code searches the Blueprint's class hierarchy.
        node_json = {
            "type": "CallFunction",
            "function_name": "K2_GetActorLocation"
        }
        r = self.call("blueprint_actions", "ue_add_blueprint_node",
                      asset_path=self._bp_path,
                      graph_name="EventGraph",
                      node_json=node_json)
        self.assertSuccess(r)

        r = self.call("blueprint_actions", "ue_compile_blueprint",
                      asset_path=self._bp_path)
        self.assertSuccess(r)

    def test_add_component(self):
        self._skip_if_no_bp()
        r = self.call("blueprint_actions", "ue_add_component_to_blueprint",
                      asset_path=self._bp_path,
                      component_class_path="/Script/Engine.StaticMeshComponent",
                      component_name="TestMeshComp")
        self.assertSuccess(r)

    def test_add_and_remove_component(self):
        self._skip_if_no_bp()
        r = self.call("blueprint_actions", "ue_add_component_to_blueprint",
                      asset_path=self._bp_path,
                      component_class_path="/Script/Engine.PointLightComponent",
                      component_name="TestLightComp")
        self.assertSuccess(r)
        r = self.call("blueprint_actions", "ue_remove_component_from_blueprint",
                      asset_path=self._bp_path,
                      component_name="TestLightComp")
        self.assertSuccess(r)

    def test_auto_layout_graph(self):
        self._skip_if_no_bp()
        r = self.call("blueprint_actions", "ue_auto_layout_graph",
                      asset_path=self._bp_path, graph_name="EventGraph")
        self.assertSuccess(r)

    # ── selection queries ───────────────────────────────────────────────────────

    def test_get_selected_bp_nodes(self):
        r = self.call("blueprint_actions", "ue_get_selected_bp_nodes")
        self.assertSuccess(r)
        self.assertIn("selected_nodes", r)

    def test_get_selected_bp_node_infos(self):
        r = self.call("blueprint_actions", "ue_get_selected_bp_node_infos")
        self.assertSuccess(r)
        self.assertIn("nodes", r)

    # ── node position / remove ──────────────────────────────────────────────────

    def _add_node(self, **node_json):
        r = self.call("blueprint_actions", "ue_add_blueprint_node",
                      asset_path=self._bp_path, graph_name="EventGraph",
                      node_json=node_json)
        self.assertSuccess(r)
        return r["node_name"]

    def test_set_blueprint_node_position(self):
        self._skip_if_no_bp()
        node = self._add_node(type="CallFunction", function_name="K2_GetActorLocation")
        r = self.call("blueprint_actions", "ue_set_blueprint_node_position",
                      asset_path=self._bp_path, graph_name="EventGraph",
                      node_name=node, pos_x=320.0, pos_y=128.0)
        self.assertSuccess(r)

    def test_remove_blueprint_node(self):
        self._skip_if_no_bp()
        node = self._add_node(type="CallFunction", function_name="K2_GetActorLocation")
        r = self.call("blueprint_actions", "ue_remove_blueprint_node",
                      asset_path=self._bp_path, graph_name="EventGraph",
                      node_name=node)
        self.assertSuccess(r)

    # ── connect pins ────────────────────────────────────────────────────────────

    def test_connect_blueprint_pins(self):
        self._skip_if_no_bp()
        event = self._add_node(type="Event", event_name="ReceiveBeginPlay")
        setter = self._add_node(type="CallFunction", function_name="K2_SetActorLocation")
        r = self.call("blueprint_actions", "ue_connect_blueprint_pins",
                      asset_path=self._bp_path, graph_name="EventGraph",
                      source_node=event, source_pin="then",
                      target_node=setter, target_pin="execute")
        self.assertSuccess(r)

    # ── build whole graph ───────────────────────────────────────────────────────

    def test_build_blueprint_graph(self):
        self._skip_if_no_bp()
        structure = {
            "nodes": [
                {"id": "evt", "type": "Event", "event_name": "ReceiveBeginPlay"},
                {"id": "loc", "type": "CallFunction", "function_name": "K2_GetActorLocation"},
            ],
            "connections": [],
        }
        r = self.call("blueprint_actions", "ue_build_blueprint_graph",
                      asset_path=self._bp_path, graph_name="EventGraph",
                      graph_structure=structure)
        self.assertSuccess(r)

    # ── component property ──────────────────────────────────────────────────────

    def test_set_component_property(self):
        self._skip_if_no_bp()
        self.call("blueprint_actions", "ue_add_component_to_blueprint",
                  asset_path=self._bp_path,
                  component_class_path="/Script/Engine.PointLightComponent",
                  component_name="PropLightComp")
        r = self.call("blueprint_actions", "ue_set_component_property",
                      asset_path=self._bp_path, component_name="PropLightComp",
                      property_name="Intensity", value="5000.0")
        self.assertSuccess(r)

    # ── node types, pin defaults, component events ──────────────────────────────

    def _try_add_node(self, **node_json):
        return self.call("blueprint_actions", "ue_add_blueprint_node",
                         asset_path=self._bp_path, node_json=node_json)

    def _pin(self, node_name, pin_name):
        info = self.call("blueprint_actions", "ue_get_blueprint_graph_info", asset_path=self._bp_path)
        node = next(n for n in info["nodes"] if n["node_name"] == node_name)
        return next(p for p in node["pins"] if p["pin_name"] == pin_name)

    def _node_count(self):
        return len(self.call("blueprint_actions", "ue_get_blueprint_graph_info",
                             asset_path=self._bp_path)["nodes"])

    def _add_component(self, cls, name):
        r = self.call("blueprint_actions", "ue_add_component_to_blueprint", asset_path=self._bp_path,
                      component_class_path=cls, component_name=name)
        self.assertSuccess(r)
        return r

    def _assert_compiles(self):
        self.assertSuccess(self.call("blueprint_actions", "ue_compile_blueprint", asset_path=self._bp_path))

    def test_spawn_actor_node(self):
        self._skip_if_no_bp()
        # Without a class this used to assert and kill the editor (#65).
        self.assertSuccess(self._try_add_node(type="SpawnActor"))
        r = self._try_add_node(type="SpawnActor", class_path="/Script/Engine.PointLight")
        self.assertSuccess(r)
        self.assertIn("Point", r["node_title"])

    def test_spawn_actor_node_bad_class(self):
        self._skip_if_no_bp()
        before = self._node_count()
        self.assertFalse(self._try_add_node(type="SpawnActor", class_path="/Script/Engine.NoSuchActor").get("success"))
        self.assertFalse(self._try_add_node(type="SpawnActor", class_path="/Script/Engine.Texture2D").get("success"))
        self.assertEqual(self._node_count(), before)

    def test_pin_defaults_object_and_class(self):
        self._skip_if_no_bp()
        path = "/Engine/EngineSounds/WhiteNoise.WhiteNoise"
        r = self._try_add_node(type="CallFunction", function_name="PlaySound2D", target="GameplayStatics",
                           pin_defaults={"Sound": path, "VolumeMultiplier": 0.5, "bIsUISound": False})
        self.assertSuccess(r)
        self.assertEqual(self._pin(r["node_name"], "Sound").get("default_object"), path)
        self.assertSuccess(self._try_add_node(type="CallFunction", function_name="GetAllActorsOfClass",
                                          target="GameplayStatics",
                                          pin_defaults={"ActorClass": "/Script/Engine.PointLight"}))
        self._assert_compiles()

    def test_pin_defaults_invalid_leaves_no_node(self):
        self._skip_if_no_bp()
        before = self._node_count()
        for defaults in ({"Sound": "/Game/No/Such.Such"}, {"VolumeMultiplier": "loud"}, {"NoSuchPin": "1"}):
            r = self._try_add_node(type="CallFunction", function_name="PlaySound2D",
                               target="GameplayStatics", pin_defaults=defaults)
            self.assertFalse(r.get("success"), defaults)
        self.assertEqual(self._node_count(), before)

    def test_set_blueprint_pin_default(self):
        self._skip_if_no_bp()
        node = self._try_add_node(type="CallFunction", function_name="Delay", target="KismetSystemLibrary")["node_name"]

        def set_default(value, pin="Duration"):
            return self.call("blueprint_actions", "ue_set_blueprint_pin_default", asset_path=self._bp_path,
                             node_name=node, pin_name=pin, default_value=value)
        self.assertSuccess(set_default("2.5"))
        self.assertEqual(float(self._pin(node, "Duration")["default_value"]), 2.5)
        self.assertFalse(set_default("soon").get("success"))
        self.assertFalse(set_default("1", pin="NoSuchPin").get("success"))
        self.assertEqual(float(self._pin(node, "Duration")["default_value"]), 2.5)

    def test_break_and_make_struct_nodes(self):
        self._skip_if_no_bp()
        for node_type in ("BreakStruct", "MakeStruct"):
            self.assertFalse(self._try_add_node(type=node_type, struct_type="NoSuchStruct").get("success"))
            r = self._try_add_node(type=node_type, struct_type="FInputChord")
            self.assertSuccess(r)
            self.assertGreater(len(r["pins"]), 1)
            # Structs with a native function get a pointer to it instead of a broken node.
            r = self._try_add_node(type=node_type, struct_type="Vector")
            self.assertFalse(r.get("success"))
            self.assertIn("CallFunction", r["message"])

    def test_component_events(self):
        self._skip_if_no_bp()
        self._add_component("/Script/Engine.BoxComponent", "Trigger")
        events = self.call("blueprint_actions", "ue_list_component_events",
                           asset_path=self._bp_path, component_name="Trigger")
        self.assertSuccess(events)
        self.assertIn("OnComponentBeginOverlap", events["events"])

        def bind(event, component="Trigger"):
            return self.call("blueprint_actions", "ue_bind_component_event", asset_path=self._bp_path,
                             component_name=component, event_name=event)
        first = bind("OnComponentBeginOverlap")
        self.assertSuccess(first)
        self.assertFalse(first["already_existed"])
        again = bind("on_component_begin_overlap")
        self.assertSuccess(again)
        self.assertTrue(again["already_existed"])
        self.assertEqual(again["node_name"], first["node_name"])
        self.assertFalse(bind("NoSuchEvent").get("success"))
        self.assertFalse(bind("OnComponentHit", component="NoSuchComp").get("success"))
        self.assertSuccess(self._try_add_node(type="ComponentBoundEvent", component_name="Trigger",
                                          event_name="OnComponentHit"))
        self._assert_compiles()

    def test_call_function_on_component(self):
        self._skip_if_no_bp()
        self._add_component("/Script/Engine.AudioComponent", "Click")
        call = self._try_add_node(type="CallFunction", function_name="Play", target="Click")
        self.assertSuccess(call)
        get = self._try_add_node(type="VariableGet", variable_name="Click")
        self.assertSuccess(get)
        self.assertSuccess(self.call("blueprint_actions", "ue_connect_blueprint_pins", asset_path=self._bp_path,
                                     source_node=get["node_name"], source_pin="Click",
                                     target_node=call["node_name"], target_pin="self"))
        self._assert_compiles()

    def test_add_component_class_resolution(self):
        self._skip_if_no_bp()
        # Wrong module, right class: resolved by name.
        self.assertEqual(self._add_component("/Script/WrongModule.SpotLightComponent", "Spot")["component_class"],
                         "SpotLightComponent")
        for cls, hint in (("/Script/Engine.SpotLight", "not a component"),
                          ("/Script/Engine.SpotLightCompo", "SpotLightComponent")):
            r = self.call("blueprint_actions", "ue_add_component_to_blueprint", asset_path=self._bp_path,
                          component_class_path=cls, component_name="Bad")
            self.assertFalse(r.get("success"))
            self.assertIn(hint, r["message"])

    def test_create_blueprint(self):
        import unreal
        from UnrealMCPython.tests.base import TEST_ROOT
        path = f"{TEST_ROOT}/MCP_CreatedBP"
        self.delete_asset(path)
        try:
            r = self.call("blueprint_actions", "ue_create_blueprint",
                          asset_path=path, parent_class_path="/Script/Engine.Actor")
            self.assertSuccess(r)
            self.assertTrue(unreal.EditorAssetLibrary.does_asset_exist(path))
        finally:
            self.delete_asset(path)

    def test_create_blueprint_bad_parent(self):
        from UnrealMCPython.tests.base import TEST_ROOT
        r = self.call("blueprint_actions", "ue_create_blueprint",
                      asset_path=f"{TEST_ROOT}/MCP_BadBP", parent_class_path="/Script/Engine.NopeXYZ")
        self.assertFalse(r.get("success"))

    def test_add_variable(self):
        self._skip_if_no_bp()
        r = self.call("blueprint_actions", "ue_add_variable",
                      asset_path=self._bp_path, variable_name="MyFloatVar", variable_type="float")
        self.assertSuccess(r)
        variables = self.call("blueprint_actions", "ue_list_blueprint_variables",
                              asset_path=self._bp_path)
        self.assertSuccess(variables)

    def test_add_variable_bad_type(self):
        self._skip_if_no_bp()
        r = self.call("blueprint_actions", "ue_add_variable",
                      asset_path=self._bp_path, variable_name="X", variable_type="notatype")
        self.assertFalse(r.get("success"))

    def test_set_variable_flags(self):
        self._skip_if_no_bp()
        self.call("blueprint_actions", "ue_add_variable",
                  asset_path=self._bp_path, variable_name="FlagVar", variable_type="bool")
        r = self.call("blueprint_actions", "ue_set_variable_flags",
                      asset_path=self._bp_path, variable_name="FlagVar",
                      instance_editable=True, expose_on_spawn=True)
        self.assertSuccess(r)
        self.assertTrue(r["applied"]["instance_editable"])

    def test_set_variable_flags_none(self):
        self._skip_if_no_bp()
        r = self.call("blueprint_actions", "ue_set_variable_flags",
                      asset_path=self._bp_path, variable_name="X")
        self.assertFalse(r.get("success"))
