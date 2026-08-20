def test_health(client):
    r=client.get('/health'); assert r.status_code==200 and r.json()['model_loaded'] is True

def test_auth_transaction_flow(client):
    r=client.post('/api/auth/register',json={'email':'test@example.com','full_name':'Test User','password':'password123'})
    assert r.status_code==201
    token=r.json()['access_token']; h={'Authorization':f'Bearer {token}'}
    tx={'amount':5000,'transaction_type':'purchase','merchant_category':'electronics','location':'Dubai','device_type':'mobile','payment_method':'wallet','transaction_hour':2,'account_age_days':20,'previous_transaction_count':5,'average_transaction_amount':100,'failed_transaction_count':2,'distance_from_usual_location':500,'is_international':True,'transaction_frequency':12}
    r=client.post('/api/transactions',json=tx,headers=h); assert r.status_code==201
    body=r.json(); assert body['prediction']['risk_score']>=0
    r=client.get('/api/transactions/'+body['transaction_id'],headers=h); assert r.status_code==200
    assert client.get('/api/analytics/overview',headers=h).status_code==200
