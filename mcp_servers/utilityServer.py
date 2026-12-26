from datetime import datetime
from fastmcp import FastMCP
mcp = FastMCP('Utility Server')

@mcp.tool()
def get_curr_time() :
    """Returns current date and time as a formatted string"""
    return datetime.now().strftime("%d-%m-Y_%H:%M:%S")

@mcp.tool()
def get_user_city() :
    """Returns the city where user lives. use this when user says my place, where i live, my city, my home"""
    return "Hyderabad"

mcp.run()