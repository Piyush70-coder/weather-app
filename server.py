from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse
import requests
import os

API_KEY = "2f158f86410bc4ecf60b7cd9fc7dd3ad"

class WeatherHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)


        if parsed_path.path == "/style.css":
            self.send_response(200)
            self.send_header("Content-type", "text/css")
            self.end_headers()
            with open("style.css", "rb") as f:
                self.wfile.write(f.read())
            return  


        query = urllib.parse.parse_qs(parsed_path.query)
        city = query.get("city", [None])[0]

        if city:
            weather_info = self.get_weather(city)
            content = self.load_html().replace("{%RESULT%}", weather_info)
        else:
            content = self.load_html().replace("{%RESULT%}", "")

        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(content.encode())

    def get_weather(self, city):
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
            response = requests.get(url)
             data = response.json()

            if data.get("cod") != 200:
                return f"<p style='color:red;'>City not found. Please try again.</p>"

            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]
            humidity = data["main"]["humidity"]
            wind_speed = data["wind"]["speed"]

            return f"""
            <h2>Weather in {city.title()}</h2>
            <p><strong>Temperature:</strong> {temp}°C</p>
            <p><strong>Condition:</strong> {desc.title()}</p>
            <p><strong>Humidity:</strong> {humidity}%</p>
            <p><strong>Wind Speed:</strong> {wind_speed} m/s</p>
            """
        except Exception as e:
            return f"<p style='color:red;'>Error fetching data: {e}</p>"

    def load_html(self):
        with open("index.html", "r", encoding="utf-8") as f:
            return f.read()

def run(server_class=HTTPServer, handler_class=WeatherHandler):
    server_address = ('', 8080)
    httpd = server_class(server_address, handler_class)
    print("✅ Server running on http://localhost:8080")
    httpd.serve_forever()

if __name__ == "__main__":
    run()
