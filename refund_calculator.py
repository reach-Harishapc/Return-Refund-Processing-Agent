from typing import Dict

class RefundCalculator:
    """Calculate refund amounts based on conditions."""
    
    def __init__(self):
        # Restocking fees by category
        self.restocking_fees = {
            'Electronics': 0.15,  # 15%
            'Home': 0.10,         # 10%
            'Clothing': 0.0,      # No fee
            'Books': 0.0
        }
    
    def calculate_refund(self, order: Dict, return_request: Dict, 
                        eligibility: Dict) -> Dict:
        """
        Calculate refund amount.
        
        Args:
            order: Order with 'price', 'category', 'shipping_cost'
            return_request: Return with 'reason', 'condition'
            eligibility: Eligibility check result
        
        Returns:
            Refund calculation
        """
        if not eligibility['eligible']:
            return {
                'refund_amount': 0,
                'refund_type': 'None',
                'breakdown': 'Return not eligible',
                'reason': eligibility['message']
            }
        
        original_price = order['price']
        shipping = order.get('shipping_cost', 0)
        category = order.get('category', 'Home')
        condition = return_request.get('condition', 'New')
        reason = return_request.get('reason', '')
        
        # Start with full price
        refund = original_price
        breakdown = []
        
        # Defective items: Full refund + shipping
        if reason == 'Defective/Damaged' or reason == 'Wrong Item Shipped':
            refund += shipping
            breakdown.append(f'Product: ${original_price:.2f}')
            breakdown.append(f'Shipping refund: ${shipping:.2f}')
            refund_type = 'Full + Shipping'
        
        # Non-defective returns
        else:
            breakdown.append(f'Product: ${original_price:.2f}')
            
            # Apply restocking fee for certain categories
            restocking_fee_pct = self.restocking_fees.get(category, 0)
            if restocking_fee_pct > 0 and condition != 'Unopened':
                restocking_fee = original_price * restocking_fee_pct
                refund -= restocking_fee
                breakdown.append(f'Restocking fee ({int(restocking_fee_pct*100)}%): -${restocking_fee:.2f}')
            
            # Condition-based deductions
            if condition == 'Used':
                condition_deduction = original_price * 0.10  # 10% for used
                refund -= condition_deduction
                breakdown.append(f'Used condition deduction (10%): -${condition_deduction:.2f}')
            elif condition == 'Damaged (Not by Customer)':
                damage_deduction = original_price * 0.20  # 20% for damage
                refund -= damage_deduction
                breakdown.append(f'Damage deduction (20%): -${damage_deduction:.2f}')
            
            # No shipping refund for non-defective
            refund_type = 'Partial' if refund < original_price else 'Full'
        
        # Ensure non-negative
        refund = max(0, refund)
        
        return {
            'refund_amount': round(refund, 2),
            'original_price': round(original_price, 2),
            'refund_type': refund_type,
            'breakdown': ' | '.join(breakdown),
            'refund_method': 'Original Payment Method'
        }

# Global refund calculator
refund_calculator = RefundCalculator()
