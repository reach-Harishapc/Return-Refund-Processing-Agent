from typing import Dict
from datetime import datetime, timedelta

class EligibilityChecker:
    """Check return eligibility based on policies."""
    
    def __init__(self):
        # Return window by category (days)
        self.return_windows = {
            'Electronics': 15,
            'Clothing': 30,
            'Home': 30,
            'Books': 30,
            'Final Sale': 0  # No returns
        }
        
        # Valid return reasons
        self.valid_reasons = [
            'Defective/Damaged',
            'Wrong Item Shipped',
            'Changed Mind',
            'Size/Fit Issue',
            'Better Price Elsewhere',
            'No Longer Needed'
        ]
    
    def check_eligibility(self, order: Dict, return_request: Dict) -> Dict:
        """
        Check if return is eligible.
        
        Args:
            order: Order details with 'order_date', 'category', 'price'
            return_request: Return request with 'return_date', 'reason', 'condition'
        
        Returns:
            Eligibility result
        """
        issues = []
        
        # Check 1: Return window
        order_date = datetime.fromisoformat(order['order_date'])
        return_date = datetime.fromisoformat(return_request.get('return_date', datetime.now().isoformat()))
        days_since_purchase = (return_date - order_date).days
        
        category = order.get('category', 'Home')
        allowed_days = self.return_windows.get(category, 30)
        
        if allowed_days == 0:
            issues.append('Final sale item - no returns allowed')
        elif days_since_purchase > allowed_days:
            issues.append(f'Outside return window ({days_since_purchase} days > {allowed_days} days allowed)')
        
        # Check 2: Return reason
        reason = return_request.get('reason', '')
        if reason not in self.valid_reasons:
            issues.append(f'Invalid return reason: {reason}')
        
        # Check 3: Product condition
        condition = return_request.get('condition', 'Used')
        if condition == 'Damaged by Customer':
            issues.append('Item damaged by customer - not eligible')
        
        # Determine eligibility
        is_eligible = len(issues) == 0
        
        if is_eligible:
            decision = 'APPROVED'
            message = 'Return request approved'
        else:
            decision = 'REJECTED'
            message = '; '.join(issues)
        
        return {
            'eligible': is_eligible,
            'decision': decision,
            'message': message,
            'days_since_purchase': days_since_purchase,
            'allowed_days': allowed_days,
            'issues': issues
        }

# Global eligibility checker
eligibility_checker = EligibilityChecker()
