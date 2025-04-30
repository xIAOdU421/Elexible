import importlib
import os,json,sys
import traceback
from PyQt6.QtCore import QStringListModel
from PyQt6.QtWidgets import QWidget, QScrollArea, QMessageBox
from PyQt6.uic.Compiler.qtproxies import QtWidgets
import copy


require_keys = [
    "name",
    "analyzer",
    "widget",
]

class PluginManager:
    def __init__(self,app_self):
        self.app_self = app_self
        self.logger = self.app_self.Logger

        self.plugin_list = []
        self.plugin_instance = []
        self.plugin_ui_instance = {}
        self.plugin_share_data = {
            "Workbook":self.app_self.ExcelManager.ExcelWorkbook,
        }


    def GetPluginList(self):
        for i in os.listdir("./CustomPlugins"):
            if os.path.isdir(os.path.join("./CustomPlugins", i)):
                with open(os.path.join("./CustomPlugins", i, "PluginConfig.json"), "r", encoding="utf-8") as f:
                    plugin_info = json.load(f)
                    # 检查插件配置文件是否有效
                    for key in require_keys:
                        if key in plugin_info.keys():
                            self.plugin_list.append(plugin_info)
                            break
                        else:
                            self.logger.logerror(f"插件 {i} 配置文件无效: 缺失 {key}")
                            break
                    self.logger.loginfo(f"插件 {i} 已加载")
        self.logger.loginfo("插件加载完成，最终列表: " + str(self.plugin_list))

    def AddPluginTab(self):
        for i in self.plugin_list:
            if i['widget'] != None and i['enabled']:
                pack_home , pack_widget = i['widget'].rsplit(".",1)
                plugin_pack_home = importlib.import_module(pack_home)
                plugin_ui = getattr(plugin_pack_home, pack_widget)()

                plugin_ui_instance = self.CreatePluginUIInstance(plugin_ui,i['name'])
                self.app_self.MainUI.PluginTab.insertTab(0,plugin_ui_instance, i["name"])
            else:
                if i['enabled']:self.logger.logwarning(f"插件 {i['name']}:可能没有交互页面")

    def CreatePluginUIInstance(self, plugin_ui,plugin_name):

        scrollArea = QScrollArea(self.app_self.MainUI.PluginTab)
        scrollArea.setObjectName("PluginScrollArea_"+plugin_name)

        plugin_widget = QWidget()
        try:
            plugin_ui.setupUi(plugin_widget)
            self.plugin_ui_instance[plugin_name] = plugin_ui
            self.logger.loginfo(f"添加后的插件实例列表: {self.plugin_ui_instance}")
        except Exception as e:
            print(f"加载插件UI失败: {e}")
            return None

        plugin_widget.setMinimumSize(16777215, 16777215)
        plugin_widget.setMaximumSize(16777215, 16777215)

        scrollArea.setWidgetResizable(False)
        scrollArea.setWidget(plugin_widget)
        return scrollArea

    def ShowPluginView(self):
        model = QStringListModel()
        plugin_list = []
        for i in self.plugin_list:
            if i['enabled']:plugin_list.append(i['name'])
            else:plugin_list.append(i['name'] + ' - 已禁用')
        model.setStringList(plugin_list)
        self.app_self.MainUI.PluginManageLB.setModel(model)

    def ClearPluginTab(self):
        for i in range(self.app_self.MainUI.PluginTab.count()):
            if not self.app_self.MainUI.PluginTab.tabText(0) in self.app_self.default_tabs:
                self.app_self.MainUI.PluginTab.removeTab(0)
                self.logger.loginfo(f"插件Widget {self.app_self.MainUI.PluginTab.tabText(0)} 已移除")
        self.plugin_ui_instance = {}

    def SetPluginState(self,state):
        self.logger.loginfo(f"待更新的插件: {self.app_self.MainUI.PluginManageLB.selectedIndexes()}")
        for plugin_name in self.app_self.MainUI.PluginManageLB.selectedIndexes():
            for i in self.plugin_list:
                if i['name'] == self.plugin_list[plugin_name.row()]['name']:
                    i['enabled'] = state

                    plugin_dir_path = os.path.join("CustomPlugins", f"{i['dir']}/PluginConfig.json")
                    self.logger.loginfo(f"插件 {plugin_dir_path} 配置已更新")
                    with open(plugin_dir_path,'w') as f:
                        json.dump(i,f,indent=2)

                    if state:
                        self.logger.loginfo(f"插件 {i['name']} 已启用")
                    else:
                        self.logger.loginfo(f"插件 {i['name']} 已禁用")
                    break

        self.LoadPlugins()

    def LoadPluginInstance(self):

        for plugin in self.plugin_list:
            if plugin['enabled']:
                pack_home, pack_analyzer = plugin['analyzer'].rsplit(".", 1)
                plugin_pack_home = importlib.import_module(pack_home)
                plugin_instance = getattr(plugin_pack_home, pack_analyzer)(
                    ShareData = self.plugin_share_data,
                    Logger=self.app_self.Logger,
                    UI = self.plugin_ui_instance[plugin['name']]
                )
                self.plugin_instance.append(plugin_instance)

    def UnloadPluginInstance(self):
        self.logger.loginfo(f"卸载插件: {self.plugin_instance}")
        for i in self.plugin_instance:
            self.logger.loginfo(f"插件 {i} 已卸载")
            del i
        self.plugin_instance = []


    def LoadPlugins(self):
        self.ClearPluginTab()
        self.UnloadPluginInstance()
        self.plugin_list = []
        # self.plugin_ui_instance = {}
        # self.plugin_instance = []
        self.GetPluginList()
        self.AddPluginTab()
        self.ShowPluginView()
        self.LoadPluginInstance()
