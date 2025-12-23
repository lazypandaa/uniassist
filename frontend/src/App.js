import React, { useState, useEffect } from 'react';
import { Send, Bot, User, Lock, Mail, Users, TrendingUp, Clock, CheckCircle, DollarSign, Activity, BarChart3, MessageSquare } from 'lucide-react';

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [token, setToken] = useState('');
  const [loginForm, setLoginForm] = useState({ username: '', password: '' });
  const [loginError, setLoginError] = useState('');
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [availableStudents, setAvailableStudents] = useState([]);
  const [showStudentList, setShowStudentList] = useState(false);
  const [currentUser, setCurrentUser] = useState(null);
  const [loginMode, setLoginMode] = useState('student'); // 'student' or 'admin'
  const [dashboardData, setDashboardData] = useState(null);
  const [recentQueries, setRecentQueries] = useState([]);
  const [queryStats, setQueryStats] = useState([]);
  const [loading, setLoading] = useState(false);

  // Fetch available students for login
  useEffect(() => {
    fetchAvailableStudents();
  }, []);

  const fetchAvailableStudents = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/students/emails');
      if (response.ok) {
        const data = await response.json();
        setAvailableStudents(data.students);
      }
    } catch (error) {
      console.log('Could not fetch student list');
    }
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoginError('');
    
    try {
      const response = await fetch('http://localhost:8000/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({
          username: loginForm.username,
          password: loginForm.password
        })
      });
      
      if (response.ok) {
        const data = await response.json();
        setToken(data.access_token);
        setIsLoggedIn(true);
        
        // Set current user info from response
        const userInfo = {
          name: data.user.name,
          role: data.user.role,
          user_type: data.user.user_type,
          email: loginForm.username
        };
        
        // For students, get student_id from available students list
        if (data.user.user_type === 'student') {
          const student = availableStudents.find(s => s.email === loginForm.username);
          if (student) {
            userInfo.student_id = student.student_id;
          }
        }
        
        setCurrentUser(userInfo);
        
        const welcomeMessage = data.user.user_type === 'admin' 
          ? `Welcome Admin ${data.user.name}! 👨‍💼 You have access to all student support analytics and can query on behalf of any student.`
          : `Hi ${data.user.name}! 👋 I'm TechEdu, your AI student support assistant. I can help you with financial aid, course registration, grades, housing, and more. What can I help you with today?`;
        
        setMessages([{
          id: 1,
          type: 'bot',
          text: welcomeMessage,
          timestamp: new Date()
        }]);
        
        // Fetch dashboard data for admin
        if (data.user.user_type === 'admin') {
          fetchAdminDashboard(data.access_token);
        }
      } else {
        const errorData = await response.json();
        setLoginError(errorData.detail || 'Invalid credentials');
      }
    } catch (error) {
      setLoginError('Cannot connect to server. Make sure backend is running on port 8000.');
    }
  };

  const fetchAdminDashboard = async (authToken) => {
    setLoading(true);
    try {
      const headers = { 'Authorization': `Bearer ${authToken}` };
      
      // Fetch KPI dashboard
      const kpiResponse = await fetch('http://localhost:8000/api/kpi/dashboard', { headers });
      if (kpiResponse.ok) {
        const kpiData = await kpiResponse.json();
        setDashboardData(kpiData);
      }
      
      // Fetch recent queries
      const queriesResponse = await fetch('http://localhost:8000/api/admin/recent-queries?limit=20', { headers });
      if (queriesResponse.ok) {
        const queriesData = await queriesResponse.json();
        setRecentQueries(queriesData.queries);
      }
      
      // Fetch query stats
      const statsResponse = await fetch('http://localhost:8000/api/admin/query-stats', { headers });
      if (statsResponse.ok) {
        const statsData = await statsResponse.json();
        setQueryStats(statsData.stats);
      }
    } catch (error) {
      console.error('Failed to fetch admin dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const selectStudent = (student) => {
    setLoginForm({
      username: student.email,
      password: 'demo123'
    });
    setShowStudentList(false);
  };

  const selectAdminLogin = () => {
    setLoginForm({
      username: 'admin',
      password: 'admin'
    });
    setLoginMode('admin');
  };

  const selectStudentLogin = () => {
    setLoginForm({
      username: '',
      password: ''
    });
    setLoginMode('student');
  };

  const sendMessage = async () => {
    if (!input.trim()) return;
    
    const userMsg = {
      id: messages.length + 1,
      type: 'user',
      text: input,
      timestamp: new Date()
    };
    
    setMessages([...messages, userMsg]);
    const currentInput = input;
    setInput('');
    
    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          student_id: currentUser?.student_id,
          message: currentInput
        })
      });
      
      if (response.ok) {
        const data = await response.json();
        const botMsg = {
          id: messages.length + 2,
          type: 'bot',
          text: data.text,
          confidence: data.confidence,
          automated: data.automated,
          timestamp: new Date()
        };
        setMessages(prev => [...prev, botMsg]);
      }
    } catch (error) {
      const errorMsg = {
        id: messages.length + 2,
        type: 'bot',
        text: 'Sorry, I\'m having trouble connecting to the server.',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMsg]);
    }
  };

  if (!isLoggedIn) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
        <div className="bg-white rounded-xl shadow-lg p-8 w-full max-w-md">
          <div className="text-center mb-8">
            <div className="w-16 h-16 bg-blue-600 rounded-full flex items-center justify-center mx-auto mb-4">
              <Bot size={32} className="text-white" />
            </div>
            <h1 className="text-2xl font-bold text-gray-900">TechEdu Student Support System</h1>
            <p className="text-gray-600">TechEdu University - AI Student Support</p>
          </div>
          
          {/* Login Mode Toggle */}
          <div className="flex gap-2 mb-6">
            <button
              onClick={selectStudentLogin}
              className={`flex-1 py-2 px-4 rounded-lg font-medium transition-colors ${
                loginMode === 'student'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              Student Login
            </button>
            <button
              onClick={selectAdminLogin}
              className={`flex-1 py-2 px-4 rounded-lg font-medium transition-colors ${
                loginMode === 'admin'
                  ? 'bg-purple-600 text-white'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              Admin Login
            </button>
          </div>
          
          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                {loginMode === 'admin' ? 'Admin Username' : 'Student Email'}
              </label>
              <div className="relative">
                <Mail size={20} className="absolute left-3 top-3 text-gray-400" />
                <input
                  type={loginMode === 'admin' ? 'text' : 'email'}
                  value={loginForm.username}
                  onChange={(e) => setLoginForm({...loginForm, username: e.target.value})}
                  className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder={loginMode === 'admin' ? 'admin' : 'student.email@techedu.edu'}
                  required
                />
              </div>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Password
              </label>
              <div className="relative">
                <Lock size={20} className="absolute left-3 top-3 text-gray-400" />
                <input
                  type="password"
                  value={loginForm.password}
                  onChange={(e) => setLoginForm({...loginForm, password: e.target.value})}
                  className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="demo123 or Student ID"
                  required
                />
              </div>
            </div>
            
            {loginError && (
              <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
                {loginError}
              </div>
            )}
            
            <button
              type="submit"
              className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition-colors font-medium"
            >
              Sign In
            </button>
          </form>
          
          {loginMode === 'student' && (
            <div className="mt-6">
              <button
                onClick={() => setShowStudentList(!showStudentList)}
                className="w-full flex items-center justify-center gap-2 p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors text-sm"
              >
                <Users size={16} />
                {showStudentList ? 'Hide' : 'Show'} Available Students
              </button>
              
              {showStudentList && (
                <div className="mt-4 max-h-60 overflow-y-auto border rounded-lg">
                  <div className="p-3 bg-gray-50 border-b">
                    <p className="text-xs text-gray-600 font-medium">
                      Click any student to login (Password: demo123)
                    </p>
                  </div>
                  {availableStudents.map((student, idx) => (
                    <button
                      key={idx}
                      onClick={() => selectStudent(student)}
                      className="w-full p-3 text-left hover:bg-blue-50 border-b border-gray-100 transition-colors"
                    >
                      <div className="font-medium text-sm text-gray-900">{student.name}</div>
                      <div className="text-xs text-gray-500">{student.email}</div>
                      <div className="text-xs text-blue-600">{student.student_id}</div>
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}
          
          <div className="mt-6 p-4 bg-blue-50 rounded-lg">
            {loginMode === 'admin' ? (
              <>
                <p className="text-sm text-purple-800 font-medium mb-2">Admin Login:</p>
                <p className="text-xs text-purple-700">• Username: admin</p>
                <p className="text-xs text-purple-700">• Password: admin</p>
                <p className="text-xs text-purple-700 mt-2">• Access all analytics and student data</p>
              </>
            ) : (
              <>
                <p className="text-sm text-blue-800 font-medium mb-2">Student Login Instructions:</p>
                <p className="text-xs text-blue-700">• Use any student email from the list above</p>
                <p className="text-xs text-blue-700">• Password: "demo123" or the Student ID</p>
                <p className="text-xs text-blue-700">• 15,000 students available in database</p>
              </>
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      <div className={`${currentUser?.user_type === 'admin' ? 'bg-purple-600' : 'bg-blue-600'} text-white p-4 flex justify-between items-center shadow-md`}>
        <div>
          <h1 className="text-xl font-bold">TechEdu Student Support System</h1>
          <p className="text-sm">
            {currentUser?.user_type === 'admin' 
              ? `Admin Dashboard - ${currentUser?.name || 'Administrator'} 👨‍💼` 
              : `Welcome, ${currentUser?.name || 'Student'}`
            }
          </p>
        </div>
        <button
          onClick={() => {
            setIsLoggedIn(false);
            setToken('');
            setCurrentUser(null);
            setMessages([]);
            setLoginMode('student');
            setDashboardData(null);
            setRecentQueries([]);
          }}
          className={`px-4 py-2 ${currentUser?.user_type === 'admin' ? 'bg-purple-700 hover:bg-purple-800' : 'bg-blue-700 hover:bg-blue-800'} rounded-lg transition-colors text-sm font-medium`}
        >
          Logout
        </button>
      </div>
      
      {/* Admin Dashboard */}
      {currentUser?.user_type === 'admin' ? (
        <div className="flex-1 overflow-y-auto p-6 bg-gray-100">
          {loading ? (
            <div className="flex items-center justify-center h-full">
              <div className="text-gray-600">Loading dashboard...</div>
            </div>
          ) : (
            <>
              {/* KPI Cards */}
              {dashboardData && (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
                  {/* Response Time Card */}
                  <div className="bg-white rounded-lg shadow-md p-5">
                    <div className="flex items-center justify-between mb-2">
                      <Clock className="text-blue-600" size={24} />
                      <span className="text-xs text-gray-500">Response Time</span>
                    </div>
                    <div className="text-2xl font-bold text-gray-900">
                      {dashboardData.response_time?.avg_response_time_minutes || 0}min
                    </div>
                    <div className="text-xs text-gray-600 mt-1">
                      Target: &lt;5 min • {dashboardData.response_time?.queries_under_5_min_percentage || 0}% under target
                    </div>
                    <div className="mt-2 text-xs font-medium text-green-600">
                      {dashboardData.response_time?.status || ''}
                    </div>
                  </div>

                  {/* Automation Rate Card */}
                  <div className="bg-white rounded-lg shadow-md p-5">
                    <div className="flex items-center justify-between mb-2">
                      <Activity className="text-purple-600" size={24} />
                      <span className="text-xs text-gray-500">Automation</span>
                    </div>
                    <div className="text-2xl font-bold text-gray-900">
                      {dashboardData.automation?.automation_rate_percentage || 0}%
                    </div>
                    <div className="text-xs text-gray-600 mt-1">
                      Target: 70% • {dashboardData.automation?.automated_queries || 0} queries
                    </div>
                    <div className="mt-2 text-xs font-medium text-green-600">
                      {dashboardData.automation?.status || ''}
                    </div>
                  </div>

                  {/* Satisfaction Card */}
                  <div className="bg-white rounded-lg shadow-md p-5">
                    <div className="flex items-center justify-between mb-2">
                      <CheckCircle className="text-green-600" size={24} />
                      <span className="text-xs text-gray-500">Satisfaction</span>
                    </div>
                    <div className="text-2xl font-bold text-gray-900">
                      {dashboardData.satisfaction?.current_satisfaction || 0}%
                    </div>
                    <div className="text-xs text-gray-600 mt-1">
                      Target: 85% • +{dashboardData.satisfaction?.improvement_points || 0} pts
                    </div>
                    <div className="mt-2 text-xs font-medium text-green-600">
                      {dashboardData.satisfaction?.status || ''}
                    </div>
                  </div>

                  {/* Cost Savings Card */}
                  <div className="bg-white rounded-lg shadow-md p-5">
                    <div className="flex items-center justify-between mb-2">
                      <DollarSign className="text-orange-600" size={24} />
                      <span className="text-xs text-gray-500">Monthly Savings</span>
                    </div>
                    <div className="text-2xl font-bold text-gray-900">
                      ${((dashboardData.cost?.monthly_savings || 0) / 1000).toFixed(0)}K
                    </div>
                    <div className="text-xs text-gray-600 mt-1">
                      Annual: ${((dashboardData.cost?.annual_savings || 0) / 1000).toFixed(0)}K
                    </div>
                    <div className="mt-2 text-xs font-medium text-green-600">
                      {dashboardData.cost?.staff_reduction_percentage || 0}% workload reduction
                    </div>
                  </div>
                </div>
              )}

              {/* Query Statistics Chart */}
              {queryStats.length > 0 && (
                <div className="bg-white rounded-lg shadow-md p-6 mb-6">
                  <div className="flex items-center gap-2 mb-4">
                    <BarChart3 className="text-purple-600" size={24} />
                    <h2 className="text-lg font-bold text-gray-900">Query Distribution (Last 7 Days)</h2>
                  </div>
                  <div className="space-y-3">
                    {queryStats.map((stat, idx) => (
                      <div key={idx} className="flex items-center gap-4">
                        <div className="w-32 text-sm font-medium text-gray-700">{stat.category}</div>
                        <div className="flex-1">
                          <div className="flex items-center gap-2">
                            <div className="flex-1 bg-gray-200 rounded-full h-6 overflow-hidden">
                              <div 
                                className="bg-purple-600 h-full flex items-center justify-end pr-2"
                                style={{ width: `${Math.min(100, (stat.count / Math.max(...queryStats.map(s => s.count))) * 100)}%` }}
                              >
                                <span className="text-xs font-medium text-white">{stat.count}</span>
                              </div>
                            </div>
                            <div className="text-xs text-gray-600 w-16">{stat.automation_rate}% auto</div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Recent Queries Table */}
              <div className="bg-white rounded-lg shadow-md p-6">
                <div className="flex items-center gap-2 mb-4">
                  <MessageSquare className="text-blue-600" size={24} />
                  <h2 className="text-lg font-bold text-gray-900">Recent Student Queries</h2>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b border-gray-200">
                        <th className="text-left p-3 font-semibold text-gray-700">Student</th>
                        <th className="text-left p-3 font-semibold text-gray-700">Query</th>
                        <th className="text-left p-3 font-semibold text-gray-700">Category</th>
                        <th className="text-center p-3 font-semibold text-gray-700">Type</th>
                        <th className="text-center p-3 font-semibold text-gray-700">Confidence</th>
                        <th className="text-left p-3 font-semibold text-gray-700">Time</th>
                      </tr>
                    </thead>
                    <tbody>
                      {recentQueries.map((query, idx) => (
                        <tr key={idx} className="border-b border-gray-100 hover:bg-gray-50">
                          <td className="p-3">
                            <div className="font-medium text-gray-900">{query.student_name}</div>
                            <div className="text-xs text-gray-500">{query.student_id}</div>
                          </td>
                          <td className="p-3 max-w-md">
                            <div className="text-gray-700 truncate">{query.query}</div>
                          </td>
                          <td className="p-3">
                            <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-xs font-medium">
                              {query.category}
                            </span>
                          </td>
                          <td className="p-3 text-center">
                            {query.automated ? (
                              <span className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs font-medium">Auto</span>
                            ) : (
                              <span className="px-2 py-1 bg-orange-100 text-orange-800 rounded text-xs font-medium">Manual</span>
                            )}
                          </td>
                          <td className="p-3 text-center font-medium text-gray-700">
                            {(query.confidence * 100).toFixed(0)}%
                          </td>
                          <td className="p-3 text-xs text-gray-600">
                            {new Date(query.timestamp).toLocaleString()}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </div>
      ) : (
        /* Student Chat Interface */
        <>
          <div className="flex-1 overflow-y-auto p-4">
            {messages.map(msg => (
              <div key={msg.id} className={`flex gap-3 mb-4 ${msg.type === 'user' ? 'flex-row-reverse' : ''}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                  msg.type === 'user' ? 'bg-blue-600' : 'bg-green-600'
                }`}>
                  {msg.type === 'user' ? <User size={18} className="text-white" /> : <Bot size={18} className="text-white" />}
                </div>
                <div className={`max-w-xl p-3 rounded-lg ${
                  msg.type === 'user' ? 'bg-blue-600 text-white' : 'bg-white shadow-md'
                }`}>
                  <p className="text-sm">{msg.text}</p>
                  {msg.confidence && (
                    <div className="mt-2 text-xs opacity-75">
                      Confidence: {(msg.confidence * 100).toFixed(0)}% • 
                      {msg.automated ? ' Automated' : ' Human Review'}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
          
          <div className="p-4 bg-white border-t">
            <div className="flex gap-2">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
                placeholder="Ask about financial aid, grades, housing, courses..."
                className="flex-1 px-4 py-2 border rounded-full focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <button
                onClick={sendMessage}
                className="px-6 py-2 bg-blue-600 text-white rounded-full hover:bg-blue-700"
              >
                <Send size={18} />
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  );
}

export default App;