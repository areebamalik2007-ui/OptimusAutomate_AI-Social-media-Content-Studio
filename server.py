import http.server
import socketserver
import json
import urllib.request
import urllib.error
import os
import random

PORT = 8000

# Load API Key from .env file
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')

env_path = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(env_path):
    with open(env_path, 'r') as f:
        for line in f:
            if line.strip() and not line.startswith('#'):
                try:
                    k, v = line.strip().split('=', 1)
                    if k in ('GROQ_API_KEY', 'OPENAI_API_KEY'):
                        OPENAI_API_KEY = v.strip(' "\'')
                except ValueError:
                    pass

class APIHandler(http.server.SimpleHTTPRequestHandler):
    
    def call_openai_api(self, prompt, system_prompt="You are an expert social media manager."):
        if not OPENAI_API_KEY:
            return "Error: Please set your OpenAI/Groq API Key in a .env file."
            
        url = 'https://api.groq.com/openai/v1/chat/completions'
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {OPENAI_API_KEY}',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        data = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }
        
        req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
        
        try:
            with urllib.request.urlopen(req) as response:
                response_data = json.loads(response.read().decode('utf-8'))
                return response_data['choices'][0]['message']['content']
        except urllib.error.URLError as e:
            return f"API Error: {str(e)}"

    def generate_dynamic_mock(self, platform, topic, tone):
        intros = [
            f"Excited to discuss {topic} today! 🚀",
            f"Let's dive into {topic}. Here's my take.",
            f"Thinking about {topic} lately... what a game-changer.",
            f"Hot take on {topic} 🔥",
            f"Ever wondered how {topic} actually works?"
        ]
        
        bodies = {
            'Professional': f"In the current business landscape, leveraging {topic} is critical for sustainable growth. Organizations must adapt quickly.",
            'Casual': f"Honestly, dealing with {topic} is kinda wild right now. Who else agrees?",
            'Promotional': f"Looking for the best solution for {topic}? We've got you covered with our latest updates!",
            'Educational': f"Did you know? Understanding {topic} involves looking at three key metrics that define success.",
            'Friendly': f"Hey everyone! Just wanted to share a quick thought about {topic}. Hope you're all having a great week!"
        }
        
        intro = random.choice(intros)
        body = bodies.get(tone, bodies['Professional'])
        
        if platform == 'Twitter/X':
            content = f"{intro} {body}\n\n#Thread"
        elif platform == 'LinkedIn':
            content = f"{intro}\n\n{body}\n\nWhat are your thoughts on this? Let's connect and discuss in the comments below."
        else:
            content = f"{intro}\n\n{body}\n\nLink in bio!"
            
        tags = f"#{topic.replace(' ', '')} #{platform.replace('/', '')} #Trending #AI"
        return f"[Notice: Using Fallback Generator - Please provide a valid OpenAI API Key in server.py]\n\n{content}", tags

    def do_POST(self):
        if self.path == '/api/generate-post':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            platform = data.get('platform', 'LinkedIn')
            topic = data.get('topic', 'General')
            tone = data.get('tone', 'Professional')
            
            # Real API Integration in the code
            prompt = f"Write a {tone} social media post for {platform} about '{topic}'. Include relevant emojis and 3-5 hashtags at the end."
            
            generated_text = self.call_openai_api(prompt)
            
            if generated_text.startswith("API Error") or generated_text.startswith("Error:"):
                # Fallback to dynamic generation so the UI doesn't look broken
                content, tags = self.generate_dynamic_mock(platform, topic, tone)
            else:
                # Split tags from text if possible, or just return it all in content
                parts = generated_text.split('#')
                if len(parts) > 1:
                    content = parts[0].strip()
                    tags = '#' + '#'.join(parts[1:]).strip()
                else:
                    content = generated_text
                    tags = ""
            
            response = {
                'content': content,
                'tags': tags
            }
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
            
        elif self.path == '/api/generate-calendar':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            duration = int(data.get('duration', 7))
            
            # Real API Integration for Calendar
            prompt = f"Create a {duration}-day social media content calendar. For each day, provide exactly 1 suggestion in this exact JSON array format: [{{\"day\": \"Day 1\", \"type\": \"Educational\", \"topic\": \"Topic here\", \"suggestion\": \"Morning\"}}]. Do not include any other text."
            
            generated_json_text = self.call_openai_api(prompt, system_prompt="You are a JSON generating assistant.")
            
            try:
                # Attempt to parse the JSON returned by OpenAI
                if generated_json_text.startswith("API Error") or generated_json_text.startswith("Error:"):
                    raise ValueError("API Error occurred")
                calendar_data = json.loads(generated_json_text)
            except:
                # Fallback if OpenAI fails or returns malformed JSON
                import random
                types = ['Educational', 'Promotional', 'Engaging/Poll', 'Behind the Scenes', 'User Testimonial']
                topics = ['Industry Trends', 'Product Feature', 'Company Culture', 'Customer Success', 'How-To Guide']
                calendar_data = []
                for i in range(1, duration + 1):
                    calendar_data.append({
                        'day': f"Day {i}",
                        'type': random.choice(types),
                        'topic': f"{random.choice(topics)}",
                        'suggestion': random.choice(['Morning (9 AM)', 'Noon (12 PM)', 'Afternoon (3 PM)', 'Evening (7 PM)'])
                    })
                
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'calendar': calendar_data}).encode('utf-8'))
            
        else:
            self.send_error(404, "Endpoint not found")

with socketserver.TCPServer(("", PORT), APIHandler) as httpd:
    print("Serving at http://localhost:" + str(PORT))
    httpd.serve_forever()
