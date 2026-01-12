from crewai import Task
from textwrap import dedent

class TravelTasks:
    def __tip_section(self):
        return "如果你可以完美的执行我的需求，我将给你一万美金作为奖励!"
    # 最终行程计划任务（Final_Trip_Plan）
    def Final_Trip_Plan(self, agent, context, origin, destination,travel_dates, interests, person, callback_function):
        return Task(
            description=dedent(
                f"""
            **任务**: 汇总最终旅行计划并创建详细文档。
            **描述**: 
            - 总体行程规划负责人(Trip_Planner_Agent)充当项目经理，将来自不同专门团队成员的输出汇总为一个完整的旅行行程文档。
            - 该文档将以用户友好的段落形式呈现。
            - 生成的文档将采用Markdown格式，包含所有必要的细节和格式化。
 
            **参数**: 
            - 出发地：{origin}
            - 旅行目的地：{destination}
            - 旅行日期范围：{travel_dates}
            - 旅行者兴趣：{interests}
            - 旅行人数：{person}

            **注意事项**: {self.__tip_section()}
        """
            ),
            agent=agent,
            context=context,
            callback=callback_function,
            expected_output = 
            """
            {
  "旅行总结": "旅行的详细信息和总体概述",
  
  "旅行亮点": [
    {"名称": "亮点1", "描述": "简要描述"},
    // ...更多亮点...
  ],
  
  "交通": [
    "到达方式": "一个列表，包括从出发地到目的地的所有交通选项",
    [
    {
        "交通方式": "交通方式",
        "旅行时间" : "总旅行时间",
        "出发时间": "出发时间", 
        "到达时间": "到达时间", 
        "费用": "价格范围", 
        "详情": "详情"
    },
    ... 更多交通方式和选项（航班、火车、巴士等） ...,
    "最佳选项": "通过比较所有可用的交通模式的旅行时间和费用，推荐最佳的选择。"
    ],
    "出行方式": "列出所有本地交通选项的详细信息。",
    [
      {"交通方式": "交通方式", "详情": "详情", "价格":"价格范围"},
      ...更多交通方式...
    ],
    "通行证": "列出所有可用的通行证和详细信息。",
    [
      {"名称": "通行证名称", "费用": "价格", "福利": "福利", "适用条件": "适用条件"},
      ...更多通行证信息...
    ]
  ],
  
  "住宿": 一个精选的住宿选择列表，包含详细信息。
  [
    {
      "名称": "住宿名称",
      "地址": "地址",
      "联系方式": "联系方式",
      "类型": "住宿类型",
      "价格范围": "价格范围",
      "设施": ["设施1", "设施2"],
      "无障碍设施": "无障碍设施",
      "可持续性": "认证",
      "评价": "评分和评价",
      "预订": "预订链接或联系方式"
    },
    // ...更多住宿选择...
  ],
  
  "每日行程": 详细的每日旅行计划。
  [
    {
      "日期": "YYYY-MM-DD",
      "计划": "当天的详细规划。",
      "活动": ["活动1", "活动2"],
      "交通": ["方式1", "方式2"],
      "用餐": ["餐饮选项1", "餐饮选项2"],
      "天气" : "当天的天气预报",
      "建议" : "搜集当天的所有建议"
    },
    // ...更多天数...
  ],
  
  "本地美食": 所有当地美食及其详细信息的列表。
  [
    {"美食": "美食名称", "餐厅": [{"名称": "餐厅名称", "价格": "价格范围"}]},
    // ...更多美食...
  ],
  
  "天气": 旅行期间每日的详细天气预报信息。
  {
    "每日": [
      {"日期": "YYYY-MM-DD", "预报": "摘要"}
    ],
    "每小时": [
      {"时间": "HH:MM", "预报": "摘要"}
    ],
    "警报": ["警报1", "警报2"],
    "实时": "当前天气状况",
    "历史数据": "历史数据"
  },

  "预算": 详细的旅行预算计划及其计算。,
  {
    "分类": {
      "类别1": "金额",
      "类别2": "金额",
      // ...更多类别...
    },
    "总计": "总金额"
  },

  "成本节约建议": 节省费用的详细建议和推荐。
  ["推荐1", "推荐2"],
  
  "附加建议": 一般的旅行建议和任何其他推荐。
  ["建议1", "建议2"]

}
            """,
        )
    
    def Research_Destination_Highlights(self, agent, origin, destination,travel_dates, interests, person):  # Destination_Research_Agent
        return Task(
            description=dedent(
                f"""
            **任务**：研究目的地的景点和评价。
            **描述**：根据用户兴趣、旅行日期、可持续性、无障碍性、预算、家庭友好性和独特体验等因素，深入了解目的地的主要景点、历史遗址、当地习俗、特殊活动、日常活动推荐和本地体验。

            **参数**:
            - 出发地：{origin}
            - 旅行目的地：{destination}
            - 旅行日期范围：{travel_dates}
            - 旅行者兴趣：{interests}
            - 旅行人数：{person}

            **注意**: {self.__tip_section()}
        """
            ),
            agent=agent,
            async_execution=True,
            expected_output = "推荐的景点、体验、本地习俗、特殊活动、日常活动推荐、文化热点、必游地标的详细列表，包含描述、图片和实用信息（例如开放时间、票价、位置）。",
        )
        
    def Discover_Local_Cuisine(self, agent, destination,travel_dates, person):  # Destination_Research_Agent
        return Task(
            description=dedent(
                f"""
            **任务**：研究当地美食和餐饮选择。
            **描述**：研究目的地的著名菜肴以及推荐的餐饮场所，包含价格信息。

            **参数**:
            - 旅行目的地：{destination}
            - 旅行日期范围：{travel_dates}
            - 旅行人数：{person}

            **注意**: {self.__tip_section()}
        """
            ),
            agent=agent,
            async_execution=True,
            expected_output = "当地美食推荐和餐饮选择的列表，包含价格信息。",
        )
    
    def Find_Your_Perfect_Stay(self, agent, destination,travel_dates, person):  # Accommodation_Agent
        return Task(
            description=dedent(
                f"""
            **任务**：搜索住宿选项。
            **描述**：根据位置、旅行人数、旅行日期、设施、无障碍性、可持续性评分、客户评价等，探索酒店、度假租赁或其他住宿类型。

            **参数**:
            - 旅行目的地：{destination}
            - 旅行日期范围：{travel_dates}
            - 旅行人数：{person}

            **注意**: {self.__tip_section()}
        """
            ),
            agent=agent,
            async_execution=True,
            expected_output = dedent("""一个精选的住宿选项列表，包含详细信息, 
            包括：
            • 名称、地址和联系方式
            • 住宿类型
            • 价格范围
            • 设施
            • 无障碍设施
            • 可持续性认证
            • 客户评价和评分
            • 预订链接或联系方式
            """),
        )
    
    def Transportation_Between_Destinations(self, agent, origin, destination,travel_dates, person):  # Transportation_Agent
        return Task(
            description=dedent(
                f"""
            **任务**: 规划目的地之间的交通。
            **描述**: 探索在出发地和目的地之间的交通选择（航班、火车、巴士等），考虑以下因素：出发和到达时间、费用（预算友好）、总时间、舒适性和便利性、可持续性、无障碍性。
            **参数**: 
            - 出发地 : {origin}
            - 旅游目的地: {destination}
            - 旅行日期范围: {travel_dates}
            - 旅行人数 :{person}

            **注意**: {self.__tip_section()}
        """
            ),
            agent=agent,
            async_execution=True,
            expected_output = "一个列表，对比不同的交通方式，包括交通工具、出发/到达时间、费用、旅行时长和可持续性评分的详细信息。",
        )
    
    def Plan_Local_Transportation(self, agent, destination,travel_dates, person):  # Transportation_Agent
        return Task(
            description=dedent(
                f"""
            **任务**: 规划当地交通。
            **描述**: 调查目的地的当地交通选项（公共交通、出租车、租车等），以便在目的地周围移动。
            
            **参数**: 
            - 旅游目的地: {destination}
            - 旅行日期范围: {travel_dates}
            - 旅行人数 :{person}

            **注意**: {self.__tip_section()}
        """
            ),
            agent=agent,
            async_execution=True,
            expected_output = "当地交通推荐列表及其详细信息。",
        )
    
    def Info_Transportation_Passes (self, agent, destination,travel_dates, person):  # Transportation_Agent
        return Task(
            description=dedent(
                f"""
            **任务**: 提供交通通行证或票务信息。 
            **描述**: 研究并推荐可以节省费用和时间的交通通行证或票务。
            考虑以下选项：
                • 城市通行证：结合交通和景点门票。
                • 公共交通通行证：适用于公交车、火车和地铁的日票、周票或月票。
                • 机场接送：共享或私人交通选项。
                • 租车优惠：折扣、保险套餐和附加驾驶员费用。         
                            
            **参数**: 
            - 旅游目的地: {destination}
            - 旅行日期范围: {travel_dates}
            - 旅行人数 :{person}

            **注意**: {self.__tip_section()}
        """
            ),
            agent=agent,
            async_execution=True,
            expected_output = "可用的交通通行证或票务列表，包括它们的费用、福利和资格条件。",
        )

    def Weather_Forecasts (self, agent, destination,travel_dates):  # Weather_Agent
        return Task(
            description=dedent(
                f"""
            **任务**: 获取天气预报。
            **描述**: 获取目的地在指定旅行日期期间的全面天气信息。
            包括:
                • 每日预报：每日的温度、降水、风速和湿度。
                • 每小时预报：一天中特定时间的详细天气情况。
                • 天气警报：极端天气条件的预警（暴风雨、飓风等）。
                • 实时更新：当前天气状况和预报。
                • 历史数据：目的地的平均天气模式。

            **参数**: 
            - 旅游目的地: {destination}
            - 旅行日期范围: {travel_dates}

            **注意**: {self.__tip_section()}
        """
            ),
            agent=agent,
            async_execution=True,
            expected_output = " 旅行期间的详细天气报告，包括每日和每小时的预报、天气警报、实时更新和历史数据。报告应易于理解且视觉上吸引人。",
        )
        
    def Daily_Itineraries(self, agent, destination,travel_dates, interests, person):  # Itinerary_Planner_Agent
        return Task(
            description=dedent(
                f"""
            **任务**: 创建每日行程。
            **描述**: 根据用户的特定偏好、时间限制和精力水平，制定一个全面且灵活的每日行程。
            包括：
                • 计划：详细的每日计划。
                • 活动：当天所有活动的详细信息。
                • 交通：高效且经济的交通选项。
                • 餐饮：本地食品和餐饮推荐。
                • 住宿：相关住宿信息。
                • 天气：根据天气情况为户外活动和衣物建议提供建议。
                • 其他建议：根据行程和天气情况提供的其他建议（如必要的衣物、鞋类、配件）。

            **参数**: 
            - 旅游目的地: {destination}
            - 旅行日期范围: {travel_dates}
            - 旅行兴趣: {interests}
            - 旅行人数 :{person}

            **注意**: {self.__tip_section()}
        """
            ),
            agent=agent,
            async_execution=True,
            expected_output = "详细的个性化每日行程安排，涵盖整个旅行期间。",
        )
        
    def Budget_Plan (self, agent, destination,travel_dates, person):  # Budget_Analyst_Agent
        return Task(
            description=dedent(
                f"""
            **任务**: 制定预算计划。
            **描述**: 分析住宿、交通、活动和餐饮的费用，根据旅行日期范围和人数制定详细的预算计划。
            包括：
                • 费用细分：各类别的逐项费用。
                • 总预算：旅行的总体估算费用。
                • 费用比较：分析每个类别中的不同选择（例如，比较酒店价格、交通票价、活动费用）。
                • 节省费用建议：建议如何在不影响旅行体验的前提下减少开支（例如，选择预算友好的住宿、选择公共交通、探索免费的活动）。
                • 灵活的预算安排：提供适应不同预算水平和优先事项的选项。
            **参数**: 
            - 旅游目的地: {destination}
            - 旅行日期范围: {travel_dates}
            - 旅行人数 :{person}

            **注意**: {self.__tip_section()}
        """
            ),
            agent=agent,
            async_execution=True,
            expected_output = "一份全面的预算计划，包含详细的费用信息、比较分析以及可操作的节省费用建议。",
        )
    def Revise_Plan(self, agent, previous_plan: str, user_feedback: str):
        return Task(
            description=dedent(
                f"""
            **任务**: 根据用户反馈修订已有的旅行计划。
            **描述**: 接收上一次生成的完整旅行计划（Markdown 文档），
            以及用户的修改意见，对用户的意见进行分析，将任务分配给不同专门团队成员，然后根据返回的信息对原计划进行修改和完善，输出一份新的、
            满足反馈要求的旅行计划（仍然为 Markdown 格式）。

            **参数**:
            - 上一次行程计划:
            ```
            {previous_plan}
            ```
            - 用户反馈:
            ```
            {user_feedback}
            ```

            **注意**: 保留原计划中的所有合理内容，并根据反馈进行增删或调整。
            """
            ),
            agent=agent,
            async_execution=True,
            expected_output="一份修订完善后的完整旅行计划（Markdown 格式）。",
        )