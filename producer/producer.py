import boto3
import json
import time
import random
from datetime import datetime
import uuid
import threading

# Configuration
S3_BUCKET = 'terraform-bucket-trung-1' 
S3_PREFIX = 'orders/'  # Folder prefix in S3
BATCH_INTERVAL_SECONDS = 300  # Flush batch every 5 minutes
MAX_BATCH_SIZE = 100  # Or when we reach 100 orders
ORDER_INTERVAL = (2, 15)  # Random interval between orders (2-15 seconds)

# Initialize S3 client
s3_client = boto3.client('s3')

# Thread-safe order buffer
order_buffer = []
buffer_lock = threading.Lock()

def generate_fake_order():
    """Generate a realistic fake e-commerce order"""
    products = [
        {'name': 'Wireless Headphones', 'price': 79.99},
        {'name': 'Smart Watch', 'price': 249.99},
        {'name': 'Laptop Stand', 'price': 45.50},
        {'name': 'USB-C Cable', 'price': 12.99},
        {'name': 'Mechanical Keyboard', 'price': 129.99},
        {'name': 'Monitor 27"', 'price': 299.99},
        {'name': 'Desk Lamp', 'price': 34.99},
        {'name': 'Webcam HD', 'price': 89.99},
    ]
    
    # Random number of items in order (1-4)
    num_items = random.randint(1, 4)
    order_items = random.sample(products, num_items)
    
    # Calculate quantities and total
    items_with_qty = []
    subtotal = 0
    for item in order_items:
        qty = random.randint(1, 3)
        line_total = item['price'] * qty
        subtotal += line_total
        items_with_qty.append({
            'product_name': item['name'],
            'price': item['price'],
            'quantity': qty,
            'line_total': round(line_total, 2)
        })
    
    tax = round(subtotal * 0.08, 2)  # 8% tax
    shipping = 0 if subtotal > 50 else 9.99
    total = round(subtotal + tax + shipping, 2)
    
    order = {
        'order_id': f"ORD-{uuid.uuid4().hex[:8].upper()}",
        'customer_id': f"CUST-{random.randint(1000, 9999)}",
        'order_timestamp': datetime.utcnow().isoformat() + 'Z',
        'items': items_with_qty,
        'subtotal': round(subtotal, 2),
        'tax': tax,
        'shipping': shipping,
        'total': total,
        'payment_method': random.choice(['credit_card', 'debit_card', 'paypal', 'apple_pay']),
        'status': 'confirmed',
        'shipping_address': {
            'city': random.choice(['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix']),
            'state': random.choice(['NY', 'CA', 'IL', 'TX', 'AZ']),
            'zip': f"{random.randint(10000, 99999)}"
        }
    }
    
    return order

def upload_batch_to_s3(orders):
    """Upload batch of orders to S3 with date partitioning"""
    if not orders:
        return False
    
    try:
        # Create partition path (year=YYYY/month=MM/day=DD)
        now = datetime.utcnow()
        partition_path = f"{S3_PREFIX}year={now.year}/month={now.month:02d}/day={now.day:02d}/"
        
        # Create filename with timestamp
        timestamp = now.strftime('%Y%m%d_%H%M%S')
        filename = f"{partition_path}orders_{timestamp}.json"
        
        # Create batch object
        batch = {
            'batch_id': str(uuid.uuid4()),
            'batch_timestamp': now.isoformat() + 'Z',
            'order_count': len(orders),
            'orders': orders
        }
        
        # Convert to JSON
        batch_json = json.dumps(batch, indent=2)
        
        # Upload to S3
        s3_client.put_object(
            Bucket=S3_BUCKET,
            Key=filename,
            Body=batch_json,
            ContentType='application/json'
        )
        
        total_revenue = sum(order['total'] for order in orders)
        print(f"\n✓ Batch uploaded: {filename}")
        print(f"  Orders in batch: {len(orders)}")
        print(f"  Total revenue: ${total_revenue:,.2f}")
        
        return True
    
    except Exception as e:
        print(f"\n✗ Error uploading batch to S3: {str(e)}")
        return False

def flush_buffer():
    """Flush the order buffer to S3"""
    global order_buffer
    
    with buffer_lock:
        if order_buffer:
            orders_to_upload = order_buffer.copy()
            order_buffer = []
        else:
            return
    
    upload_batch_to_s3(orders_to_upload)

def batch_flusher():
    """Background thread that flushes buffer periodically"""
    while True:
        time.sleep(BATCH_INTERVAL_SECONDS)
        flush_buffer()

def main():
    """Main producer loop"""
    print(f"Starting e-commerce order producer...")
    print(f"Target S3 Bucket: {S3_BUCKET}")
    print(f"Batch interval: {BATCH_INTERVAL_SECONDS} seconds")
    print(f"Max batch size: {MAX_BATCH_SIZE} orders")
    print(f"Order interval: {ORDER_INTERVAL[0]}-{ORDER_INTERVAL[1]} seconds")
    print(f"Press Ctrl+C to stop\n")
    
    # Start background flusher thread
    flusher_thread = threading.Thread(target=batch_flusher, daemon=True)
    flusher_thread.start()
    
    order_count = 0
    
    try:
        while True:
            # Generate fake order
            order = generate_fake_order()
            
            # Add to buffer
            with buffer_lock:
                order_buffer.append(order)
                current_buffer_size = len(order_buffer)
            
            order_count += 1
            print(f"Order generated: {order['order_id']} | "
                  f"Total: ${order['total']:,.2f} | "
                  f"Buffer: {current_buffer_size}/{MAX_BATCH_SIZE}")
            
            # Flush if buffer is full
            if current_buffer_size >= MAX_BATCH_SIZE:
                print(f"\n→ Buffer full, flushing...")
                flush_buffer()
            
            # Random wait before next order (simulates real traffic)
            wait_time = random.uniform(ORDER_INTERVAL[0], ORDER_INTERVAL[1])
            time.sleep(wait_time)
    
    except KeyboardInterrupt:
        print(f"\n\n→ Stopping producer...")
        print(f"→ Flushing remaining {len(order_buffer)} orders...")
        flush_buffer()
        print(f"\nTotal orders generated: {order_count}")
    
    except Exception as e:
        print(f"\nUnexpected error: {str(e)}")
        flush_buffer()

if __name__ == "__main__":
    main()