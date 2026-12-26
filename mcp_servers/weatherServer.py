import requests
from fastmcp import FastMCP

mcp = FastMCP('Weather Server')

@mcp.tool()
def get_city_weather(city) :
    """Returns the weather of city entered by user"""
    url = f"https://wttr.in/{city}"
    response = requests.get(url, timeout=10)
    response.raise_for_status() # It will raise HTTPError if something goes wrong with response
    return response.text

mcp.run()