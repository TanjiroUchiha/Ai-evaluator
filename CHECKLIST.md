# MongoDB Integration Testing Checklist

## Prerequisites Checklist

### 1. MongoDB Setup
- [ ] MongoDB installed locally OR MongoDB Atlas cluster created
- [ ] MongoDB service running and accessible
- [ ] Network connectivity to MongoDB confirmed

### 2. Environment Configuration
- [ ] `.env` file created from `.env.example`
- [ ] `MONGODB_URL` set correctly (local: `mongodb://localhost:27017` or Atlas URL)
- [ ] `MONGODB_DATABASE` set (default: `ai_evaluator`)
- [ ] AI API keys configured (optional for testing without AI evaluation)

### 3. Python Dependencies
- [ ] Run `pip install -r requirements.txt`
- [ ] All packages installed successfully
- [ ] No version conflicts

## Testing Checklist

### 1. Basic MongoDB Connection Test
```bash
python test_system/test_mongodb.py
```

**Expected Output:**
- All tests should pass
- Success rate: 100%
- Database health: healthy
- All CRUD operations working

### 2. API Server Test
```bash
# Start the API server
python -m api.fastapi_server
```

**Test these endpoints:**
- [ ] `GET http://localhost:8000/health/database` - Should return healthy status
- [ ] `GET http://localhost:8000/stats/system` - Should return system statistics
- [ ] `POST http://localhost:8000/users/register` - Should create user successfully
- [ ] `GET http://localhost:8000/leaderboard` - Should return leaderboard data

### 3. WebSocket Server Test
```bash
# Start WebSocket server (in separate terminal)
python -m websockets.websocket_server
```

**Expected:**
- [ ] Server starts without errors
- [ ] WebSocket connection accepted
- [ ] No authentication errors

### 4. Integration Test
```bash
python main_mongodb.py
```

**Expected Output:**
- MongoDB connection successful
- User management working
- Battle persistence working
- Learning engine working
- All system statistics available

## File Structure Verification

Check these files exist and have correct MongoDB integration:

### Core Database Files
- [ ] `database/mongodb_connection.py` - MongoDB connection manager
- [ ] `database/mongodb_models.py` - Data models and schemas
- [ ] `config.py` - Updated with MongoDB configuration
- [ ] `.env.example` - MongoDB environment variables

### Updated System Files
- [ ] `api/fastapi_server.py` - MongoDB-backed API endpoints
- [ ] `multiplayer/live_battle.py` - MongoDB battle persistence
- [ ] `learning/learning_engine.py` - MongoDB user profiles
- [ ] `requirements.txt` - MongoDB dependencies included

## Troubleshooting Guide

### Common Issues and Solutions

#### 1. Connection Failed
**Error:** `Failed to connect to MongoDB`

**Solutions:**
- Check MongoDB service is running
- Verify connection string in `.env`
- For local MongoDB: `mongod` process running
- For Atlas: Check network connectivity and whitelist

#### 2. Import Errors
**Error:** `ModuleNotFoundError: No module named 'motor'`

**Solution:**
```bash
pip install -r requirements.txt
```

#### 3. Authentication Issues
**Error:** Authentication failed for MongoDB Atlas

**Solutions:**
- Verify username/password in connection string
- Check IP whitelist in Atlas
- Ensure user has proper permissions

#### 4. Database Creation Issues
**Error:** Database not created automatically

**Solutions:**
- MongoDB should create database automatically on first write
- Check user permissions for database creation
- Manually create database if needed

#### 5. Index Creation Issues
**Error:** Index creation failed

**Solutions:**
- Check MongoDB version compatibility
- Verify user has index creation permissions
- Check for existing indexes with same name

## Performance Verification

### 1. Connection Pooling
- [ ] Multiple concurrent connections work
- [ ] Connection reuse working
- [ ] No connection leaks

### 2. Query Performance
- [ ] Indexes are being used (check with `explain()`)
- [ ] Query times under 100ms for basic operations
- [ ] Large dataset queries work efficiently

### 3. Data Integrity
- [ ] All required fields present
- [ ] Data types preserved correctly
- [ ] No data corruption

## Production Readiness Checklist

### 1. Security
- [ ] Authentication enabled for MongoDB
- [ ] SSL/TLS enabled for connections
- [ ] Network access restricted
- [ ] Environment variables properly set

### 2. Backup Strategy
- [ ] MongoDB backup plan in place
- [ ] Data recovery procedures documented
- [ ] Regular backup schedule configured

### 3. Monitoring
- [ ] MongoDB metrics monitoring set up
- [ ] Application performance monitoring
- [ ] Error logging and alerting

### 4. Scalability
- [ ] Connection pooling configured
- [ ] Index optimization complete
- [ ] Sharding strategy if needed
- [ ] Read replicas configured if needed

## Quick Test Commands

### 1. Test MongoDB Connection
```bash
python -c "
import asyncio
from database.mongodb_connection import db_connection
async def test():
    if await db_connection.connect():
        print('MongoDB connection successful!')
        health = await db_connection.health_check()
        print(f'Database health: {health[\"status\"]}')
        await db_connection.disconnect()
    else:
        print('MongoDB connection failed!')
asyncio.run(test())
"
```

### 2. Test API Health
```bash
curl http://localhost:8000/health/database
```

### 3. Test Database Operations
```bash
python test_system/test_mongodb.py
```

## Success Indicators

Your MongoDB integration is working correctly when:

1. **All tests pass** in `test_mongodb.py`
2. **API server starts** without database errors
3. **Health check** returns healthy status
4. **Data persistence** works across server restarts
5. **Real-time features** work with WebSocket integration
6. **Performance** is acceptable for your use case

## Final Verification

Run this complete test sequence:

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Test MongoDB connection
python test_system/test_mongodb.py

# 3. Test API server
python -m api.fastapi_server &
sleep 3
curl http://localhost:8000/health/database
pkill -f "uvicorn"

# 4. Test integration
python main_mongodb.py
```

If all these steps complete successfully, your MongoDB integration is working perfectly!
