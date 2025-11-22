import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import json

from eligibility_checker import eligibility_checker
from fraud_detector import fraud_detector
from refund_calculator import refund_calculator
from database import return_db

load_dotenv("../.env")

if not os.environ.get('GOOGLE_API_KEY'):
    raise ValueError("GOOGLE_API_KEY not found")

gemini_llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.7)

@tool
def process_return_request(order_id: int, reason: str, condition: str = "New") -> str:
    """Process a return request. Returns JSON with decision and refund."""
    try:
        orders = return_db.get_all_orders()
        order = next((o for o in orders if o['id'] == order_id), None)
        
        if not order:
            return json.dumps({"error": "Order not found"})
        
        return_request = {'reason': reason, 'condition': condition}
        
        # Check eligibility
        eligibility = eligibility_checker.check_eligibility(order, return_request)
        
        # Detect fraud
        customer_history = [{'type': 'order'}, {'type': 'order'}]  # Simplified
        customer = {'id': order['customer_id']}
        fraud_check = fraud_detector.detect_fraud(customer, return_request, customer_history)
        
        # Calculate refund
        refund_calc = refund_calculator.calculate_refund(order, return_request, eligibility)
        
        return json.dumps({
            'order_id': order_id,
            'product': order['product_name'],
            'eligibility': eligibility,
            'fraud_check': fraud_check,
            'refund': refund_calc
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def analyze_return_reason(reason_text: str) -> str:
    """Use Gemini to categorize and analyze return reason. Returns category and insights."""
    try:
        prompt = f"""Analyze this return reason: "{reason_text}"

Provide:
1. Category (Defective/Wrong Item/Changed Mind/Other)
2. Sentiment (Satisfied/Neutral/Dissatisfied)
3. Key insight

Under 60 words."""
        
        return gemini_llm.invoke(prompt).content
    except Exception as e:
        return f"Error: {str(e)}"

llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.7)
tools = [process_return_request, analyze_return_reason]

prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a Return/Refund Processing AI Assistant.

Use process_return_request for automated processing.
Use analyze_return_reason for Gemini analysis.

Remember: Balance customer satisfaction with fraud prevention."""),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

def main():
    result = agent_executor.invoke({"input": "Process return for order 1"})
    print(result['output'])

if __name__ == '__main__':
    main()
