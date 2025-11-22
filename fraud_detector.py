from typing import Dict, List

class FraudDetector:
    """Detect fraudulent return patterns."""
    
    def __init__(self):
        pass
    
    def detect_fraud(self, customer: Dict, return_request: Dict, 
                     customer_history: List[Dict]) -> Dict:
        """
        Detect fraud in return request.
        
        Args:
            customer: Customer info with 'id', 'name'
            return_request: Current return request
            customer_history: Past orders and returns
        
        Returns:
            Fraud analysis
        """
        red_flags = []
        risk_score = 0
        
        # Calculate customer's return rate
        total_orders = len([h for h in customer_history if h['type'] == 'order'])
        total_returns = len([h for h in customer_history if h['type'] == 'return'])
        
        return_rate = (total_returns / total_orders * 100) if total_orders > 0 else 0
        
        # Flag 1: High return rate
        if return_rate > 50:
            red_flags.append(f'Very high return rate ({return_rate:.0f}%)')
            risk_score += 40
        elif return_rate > 30:
            red_flags.append(f'High return rate ({return_rate:.0f}%)')
            risk_score += 25
        
        # Flag 2: Frequent recent returns
        recent_returns = [h for h in customer_history if h['type'] == 'return'][-5:]
        if len(recent_returns) >= 3:
            red_flags.append(f'Multiple recent returns ({len(recent_returns)} in last 5 transactions)')
            risk_score += 20
        
        # Flag 3: Wardrobing pattern (return after expected use)
        condition = return_request.get('condition', 'New')
        reason = return_request.get('reason', '')
        
        if condition == 'Used' and reason == 'Changed Mind':
            red_flags.append('Possible wardrobing (used item, changed mind)')
            risk_score += 25
        
        # Flag 4: Suspicious timing
        if return_rate > 40 and len(recent_returns) >= 2:
            red_flags.append('Pattern of serial returns')
            risk_score += 15
        
        # Determine risk level
        if risk_score >= 60:
            risk_level = 'High'
            recommendation = 'Manual review required'
        elif risk_score >= 30:
            risk_level = 'Medium'
            recommendation = 'Additional verification suggested'
        else:
            risk_level = 'Low'
            recommendation = 'Process normally'
        
        return {
            'risk_score': min(risk_score, 100),
            'risk_level': risk_level,
            'return_rate': round(return_rate, 1),
            'red_flags': red_flags,
            'recommendation': recommendation,
            'is_suspicious': risk_score >= 30
        }

# Global fraud detector
fraud_detector = FraudDetector()
