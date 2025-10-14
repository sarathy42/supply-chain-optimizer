const API_BASE = 'http://localhost:5000/api';

async function optimizeRoute() {
    const start = document.getElementById('start-location').value;
    const end = document.getElementById('end-location').value;
    
    try {
        const response = await fetch(`${API_BASE}/optimize-route`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ start, end })
        });
        
        const data = await response.json();
        document.getElementById('route-result').innerHTML = `
            <strong>Optimal Path:</strong> ${data.path.join(' → ')}<br>
            <strong>Total Distance:</strong> ${data.distance} miles
        `;
    } catch (error) {
        document.getElementById('route-result').innerHTML = 'Error optimizing route';
    }
}

async function calculateEOQ() {
    const demand = parseInt(document.getElementById('demand').value);
    const orderingCost = parseInt(document.getElementById('ordering-cost').value);
    const holdingCost = parseInt(document.getElementById('holding-cost').value);
    
    try {
        const response = await fetch(`${API_BASE}/calculate-inventory`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ demand, ordering_cost: orderingCost, holding_cost: holdingCost })
        });
        
        const data = await response.json();
        document.getElementById('eoq-result').innerHTML = `
            <strong>Economic Order Quantity:</strong> ${data.eoq.toFixed(2)} units
        `;
    } catch (error) {
        document.getElementById('eoq-result').innerHTML = 'Error calculating EOQ';
    }
}

async function forecastDemand() {
    const historicalData = document.getElementById('historical-data').value
        .split(',')
        .map(item => parseInt(item.trim()))
        .filter(item => !isNaN(item));
    
    try {
        const response = await fetch(`${API_BASE}/forecast-demand`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ historical_data: historicalData })
        });
        
        const data = await response.json();
        document.getElementById('forecast-result').innerHTML = `
            <strong>Forecasted Demand:</strong> ${data.forecast.toFixed(2)} units
        `;
    } catch (error) {
        document.getElementById('forecast-result').innerHTML = 'Error forecasting demand';
    }
}

async function createOrder() {
    const productId = parseInt(document.getElementById('product').value);
    const quantity = parseInt(document.getElementById('quantity').value);
    const destination = document.getElementById('destination').value;
    const priority = parseInt(document.getElementById('priority').value);
    
    try {
        const response = await fetch(`${API_BASE}/orders`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                product_id: productId, 
                quantity, 
                destination, 
                priority 
            })
        });
        
        const data = await response.json();
        document.getElementById('order-result').innerHTML = `
            Order created successfully with ID: ${data.id}
        `;
        
        loadOrders();
    } catch (error) {
        document.getElementById('order-result').innerHTML = 'Error creating order';
    }
}

async function loadOrders() {
    try {
        const response = await fetch(`${API_BASE}/orders`);
        const orders = await response.json();
        
        const tbody = document.querySelector('#orders-table tbody');
        tbody.innerHTML = '';
        
        orders.forEach(order => {
            const row = document.createElement('tr');
            
            let productName = 'Unknown';
            if (order.product_id === 1) productName = 'Laptop';
            else if (order.product_id === 2) productName = 'Smartphone';
            else if (order.product_id === 3) productName = 'Desk Chair';
            
            let priorityClass = 'priority-low';
            if (order.priority === 1) priorityClass = 'priority-medium';
            else if (order.priority === 2) priorityClass = 'priority-high';
            
            row.innerHTML = `
                <td>${order.id}</td>
                <td>${productName}</td>
                <td>${order.quantity}</td>
                <td>${order.destination}</td>
                <td class="${priorityClass}">${order.priority === 0 ? 'Low' : order.priority === 1 ? 'Medium' : 'High'}</td>
                <td><span class="status status-${order.status.toLowerCase()}">${order.status}</span></td>
                <td>${new Date(order.created_at).toLocaleString()}</td>
            `;
            
            tbody.appendChild(row);
        });
    } catch (error) {
        console.error('Error loading orders:', error);
    }
}

async function processOrder() {
    try {
        const response = await fetch(`${API_BASE}/process-order`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        alert(`Order ${data.id} processed successfully`);
        
        loadOrders();
    } catch (error) {
        alert('Error processing order');
    }
}

document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('orders-table')) {
        loadOrders();
    }
});