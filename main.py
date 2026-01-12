# main.py

import os
import logging
import time
import random
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed
from crewai import Crew, Process
from agents import TravelAgents
from tasks.tasks import TravelTasks
from tools.file_io import save_markdown
# main.py
from agents import TravelAgents  # 现在应该能正常导入
os.environ["CREWAI_TELEMETRY_DISABLED"] = "True"
logging.basicConfig(level=logging.INFO)
load_dotenv()

class TripCrew:
    def __init__(self, origin, destination, date_range, interests, person, max_workers=5):
        self.origin      = origin
        self.destination = destination
        self.date_range  = date_range
        self.interests   = interests
        self.person      = person
        # 恢复到 5
        self.max_workers = max_workers

    def run(self):
        agents  = TravelAgents()
        tasks_d = TravelTasks()

        # 实例化 agents...
        tp = agents.Trip_Planner_Agent()
        dr = agents.Destination_Research_Agent()
        ac = agents.Accommodation_Agent()
        tr = agents.Transportation_Agent()
        we = agents.Weather_Agent()
        it = agents.Itinerary_Planner_Agent()
        ba = agents.Budget_Analyst_Agent()

        shared_inputs = {
            "destination":   self.destination,
            "date_range":    self.date_range,
            "num_people":    self.person,
            "budget":        None,
            "preferences":   self.interests,
            "accommodation": "",
            "transportation": "",
            "activities":    "",
            "meal_budget":   ""
        }

        task_mapping = {
            "Research_Destination_Highlights": tasks_d.Research_Destination_Highlights(
                dr, self.origin, self.destination, self.date_range, self.interests, self.person),
            "Discover_Local_Cuisine": tasks_d.Discover_Local_Cuisine(
                dr, self.destination, self.date_range, self.person),
            "Find_Your_Perfect_Stay": tasks_d.Find_Your_Perfect_Stay(
                ac, self.destination, self.date_range, self.person),
            "Transportation_Between_Destinations": tasks_d.Transportation_Between_Destinations(
                tr, self.origin, self.destination, self.date_range, self.person),
            "Plan_Local_Transportation": tasks_d.Plan_Local_Transportation(
                tr, self.destination, self.date_range, self.person),
            "Info_Transportation_Passes": tasks_d.Info_Transportation_Passes(
                tr, self.destination, self.date_range, self.person),
            "Weather_Forecasts": tasks_d.Weather_Forecasts(
                we, self.destination, self.date_range),
            "Daily_Itineraries": tasks_d.Daily_Itineraries(
                it, self.destination, self.date_range, self.interests, self.person),
            "Budget_Plan": tasks_d.Budget_Plan(
                ba, self.destination, self.date_range, self.person),
        }

        results = {}

        def run_with_retry(task, tries=3, base_delay=0.5):
            last_exc = None
            for attempt in range(1, tries+1):
                try:
                    return Crew(
                        agents=[task.agent],
                        tasks=[task],
                        process=Process.sequential,
                        verbose=False
                    ).kickoff(shared_inputs)
                except Exception as e:
                    last_exc = e
                    if attempt < tries:
                        delay = base_delay * (2 ** (attempt-1))
                        # 加入少许抖动，避免集体重试击穿
                        delay = delay + random.uniform(0, 0.2)
                        logging.warning(f"[{task.agent.role}] 尝试 {attempt} 失败，{delay:.1f}s 后重试")
                        time.sleep(delay)
                    else:
                        logging.error(f"[{task.agent.role}] 重试 {tries} 次后仍失败")
            raise last_exc

        # 线程池并发
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_name = {
                executor.submit(run_with_retry, task): name
                for name, task in task_mapping.items()
            }
            for future in as_completed(future_to_name):
                name = future_to_name[future]
                try:
                    out = future.result()
                    results[name] = out
                    logging.info(f"✅ {name} 完成")
                except Exception:
                    logging.exception(f"❌ {name} 最终失败")
                    raise

        # 最终汇总
        final_task = tasks_d.Final_Trip_Plan(
            tp, list(task_mapping.values()),
            self.origin, self.destination, self.date_range, self.interests, self.person,
            save_markdown
        )
        plan = Crew(
            agents=[tp],
            tasks=[final_task],
            process=Process.sequential,
            verbose=True
        ).kickoff(shared_inputs)
        return plan, [dr, ac, tr, we, it, ba, tp], shared_inputs



if __name__ == "__main__":
    # 初始参数
    origin      = "上海"
    destination = "西安"
    date_range  = "2025年8月1日至2025年8月5日"
    interests   = "好吃的, 好玩的, 适合拍照打卡"
    person      = 3

    # 生成初版行程，并获取 Agent 列表和 shared_inputs
    trip_crew = TripCrew(origin, destination, date_range, interests, person, max_workers=5)
    plan, agents_list, shared_inputs = trip_crew.run()

    # 转为纯文本并保存初版 Markdown
    plan_text = str(plan)
    md_path = save_markdown(plan_text)
    print("\n=== 初版行程 ===\n")
    print(plan_text)
    print(f"\n[已保存初版 Markdown] {md_path}")

    # 进入用户反馈—修订循环
    tasks_d = TravelTasks()
    while True:
        feedback = input("\n请输入您的修改意见（直接回车以退出）：\n")
        if not feedback.strip():
            print("感谢使用，祝您旅途愉快！")
            break

        # 构造修订任务，使用纯字符串 previous_plan
        revise_task = tasks_d.Revise_Plan(
            agents_list[-1],  # Trip_Planner_Agent
            previous_plan=plan_text,
            user_feedback=feedback
        )

        # 执行修订，传入所有 Agent 以便分工
        revised = Crew(
            agents=agents_list,
            tasks=[revise_task],
            process=Process.sequential,
            verbose=True
        ).kickoff({
            **shared_inputs,
            "previous_plan": plan_text,
            "user_feedback": feedback
        })

        # 更新并打印和保存
        plan_text = str(revised)
        md_path = save_markdown(plan_text)
        print("\n=== 修订后行程 ===\n")
        print(plan_text)
        print(f"\n[已保存修订版 Markdown] {md_path}")
