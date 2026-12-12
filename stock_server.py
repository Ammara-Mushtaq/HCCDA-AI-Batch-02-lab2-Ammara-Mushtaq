"""MCP server that exposes the live stock system."""
from fastmcp import FastMCP

mcp = FastMCP("campus-mart-stock")

STOCK = {
    "milk": {"size": "1 litre", "qty": 24, "price": 280},
    "rice": {"size": "5 kg", "qty": 0, "price": 1650},
    "eggs": {"size": "1 dozen", "qty": 40, "price": 420},
    "cooking oil": {"size": "1 litre", "qty": 15, "price": 610},
    "bread": {"size": "large loaf", "qty": 30, "price": 180},
    "tea": {"size": "500 g", "qty": 8, "price": 950},
}


@mcp.tool()
def check_stock(item: str) -> dict:
    """Check whether a product is in stock at Campus Mart and get its price in rupees."""
    query = item.lower()
    for name, info in STOCK.items():
        if name in query:
            return {
                "item": name,
                "size": info["size"],
                "in_stock": info["qty"] > 0,
                "quantity": info["qty"],
                "price_rs": info["price"],
            }
    return {"error": "item not found", "available_items": list(STOCK)}


if __name__ == "__main__":
    mcp.run()
