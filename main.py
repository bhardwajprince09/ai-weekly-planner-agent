import os
import smtplib
from email.mime.text import MIMEText
import datetime, schedule, time
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.memory import ConversationBufferMemory
from getpass import getpass
from google.colab import userdata

# ------------------- Gmail Setup -------------------
# Enter your Gmail address and App Password in Colab secrets.
# You may need to generate an App Password in your Google Account security settings.
EMAIL_ADDRESS = userdata.get('EMAIL_ADDRESS')
EMAIL_APP_PASSWORD = userdata.get('EMAIL_APP_PASSWORD')


def send_email(subject, body, to=EMAIL_ADDRESS):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to

    try:
        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(EMAIL_ADDRESS, EMAIL_APP_PASSWORD)
        server.send_message(msg)
        server.quit()
        print("✅ Email sent successfully!")
    except Exception as e:
        print("Error sending email:", e)

# ------------------- LLM Setup -------------------
# Enter your OpenAI API Key when prompted.
os.environ["OPENAI_API_KEY"] = userdata.get('OPENAI_API_KEY')

llm = ChatOpenAI(model="gpt-4o-mini", temperature=1.2)
memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

# ------------------- Planner Prompt -------------------
planner_prompt = PromptTemplate(
    input_variables=["goals", "chat_history"],
    template="""
You are a helpful and motivational weekly planner agent.
Based on the following goals:
{goals}

And previous conversations:
{chat_history}

1. Create a weekly plan (Mon-Sun) with work, personal, and rest activities.Remove line  ### Weekly Plan (Monday-Sunday)
2. Add motivational notes for each day after day name.
3. Suggest weekend fun/leisure options.
""",
)

planner_chain = LLMChain(
    llm=llm,
    prompt=planner_prompt,
    memory=memory
)

# ------------------- User Goals -------------------
user_goals = """
- Fitness: Workout 5 days a week between 11am-12pm
- Work: Practice Leetcode for DSA 2 hours between 1-3pm for Monday-Friday
- Personal: Upskill with AI and ML lectures and projects between 4pm-6pm
- Social: Visit Cafes, chill with friends and travel only on weekend i.e Saturday and Sunday
"""

# ------------------- Generate Weekly Plan -------------------
def generate_weekly_plan():
    plan = planner_chain.run(goals=user_goals)
    print("📅 Weekly Plan Generated:\n", plan)
    return plan

weekly_plan = generate_weekly_plan()

# ------------------- Extract Today's Plan -------------------
def get_today_plan(weekly_plan: str) -> str:
    today = datetime.datetime.now().strftime("%A")
    lines = weekly_plan.splitlines()
    today_plan = []
    capture = False
    for line in lines:
        if today in line:
            capture = True
            today_plan.append(line)
            continue
        if capture and line.strip() == "":
            break
        if capture:
            today_plan.append(line)
    return "\n".join(today_plan) if today_plan else f"No plan found for {today}!"

# ------------------- Daily Reminder -------------------
def daily_reminder():
    today_plan = get_today_plan(weekly_plan)
    send_email("🌟 Today's Planner", today_plan[:2000])
    print(f"✅ Daily planner email sent for {datetime.datetime.now().strftime('%A')}:\n{today_plan}")

# ------------------- Scheduler -------------------
# Refresh weekly plan every Sunday at 00:01
def refresh_weekly_plan():
    global weekly_plan
    print("🔄 Refreshing weekly plan...")
    weekly_plan = generate_weekly_plan()

#schedule.every().sunday.at("00:01").do(refresh_weekly_plan)
# Send daily reminder at 9:00 AM
schedule.every().day.at("11:32").do(daily_reminder)

print("Scheduler started... running pending tasks. Press Stop to end in Colab.")
while True:
    schedule.run_pending()
    time.sleep(60)