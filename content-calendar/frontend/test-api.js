const axios = require('axios');

async function testAPI() {
  try {
    console.log('Testing API connection...');
    const response = await axios.get('http://localhost:8888/posts');
    console.log('✅ API Response successful');
    console.log('📊 Posts count:', response.data.length);
    console.log('🔍 First post sample:', JSON.stringify(response.data[0], null, 2));

    // Test CORS
    console.log('🌐 Response headers:', response.headers);

  } catch (error) {
    console.error('❌ API Error:', error.message);
    if (error.response) {
      console.error('📄 Status:', error.response.status);
      console.error('📄 Data:', error.response.data);
    }
  }
}

testAPI();