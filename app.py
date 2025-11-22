from flask import Flask, render_template, request, redirect
from database import return_db
from eligibility_checker import eligibility_checker
from fraud_detector import fraud_detector
from refund_calculator import refund_calculator

app = Flask(__name__)

@app.route('/')
def index():
    orders = return_db.get_all_orders()
    returns = return_db.get_all_returns()
    
    return render_template('dashboard.html', orders=orders, returns=returns,
                         total_returns=len(returns))

@app.route('/process/<int:order_id>')
def process_return(order_id):
    orders = return_db.get_all_orders()
    order = next((o for o in orders if o['id'] == order_id), None)
    
    if not order:
        return "Order not found", 404
    
    return render_template('process.html', order=order,
                         reasons=eligibility_checker.valid_reasons)

@app.route('/submit_return', methods=['POST'])
def submit_return():
    order_id = int(request.form['order_id'])
    reason = request.form['reason']
    condition = request.form['condition']
    
    orders = return_db.get_all_orders()
    order = next((o for o in orders if o['id'] == order_id), None)
    
    if order:
        return_request = {'reason': reason, 'condition': condition}
        eligibility = eligibility_checker.check_eligibility(order, return_request)
        
        customer_history = [{'type': 'order'}]
        fraud_check = fraud_detector.detect_fraud({'id': order['customer_id']}, return_request, customer_history)
        
        refund_calc = refund_calculator.calculate_refund(order, return_request, eligibility)
        
        # Save return
        return_db.add_return({
            'order_id': order_id,
            'reason': reason,
            'condition': condition,
            'status': eligibility['decision'],
            'refund_amount': refund_calc['refund_amount']
        })
    
    return redirect('/')

if __name__ == '__main__':
    try:
        if len(return_db.get_all_orders()) == 0:
            return_db.generate_sample_data()
    except:
        pass
    
    app.run(debug=True, port=5025)
