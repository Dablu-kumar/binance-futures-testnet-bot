import os
import click
from dotenv import load_dotenv
from src.client import (
    BinanceFuturesClient,
    BinanceError,
    BinanceValidationError,
    BinanceAPIError,
    BinanceNetworkError,
)
from src.logger import logger

# Load environment variables from .env file
load_dotenv()

@click.command()
@click.argument("symbol", type=str)
@click.argument("side", type=click.Choice(["BUY", "SELL"], case_sensitive=False))
@click.argument("order_type", type=click.Choice(["MARKET", "LIMIT"], case_sensitive=False))
@click.argument("quantity", type=float)
@click.option("--price", type=float, help="Limit price (required for LIMIT orders).")
def place_order_cli(symbol: str, side: str, order_type: str, quantity: float, price: float):
    """
    Binance Futures Testnet (USDT-M) Order Placement CLI.
    
    SYMBOL: e.g. BTCUSDT\n
    SIDE: BUY or SELL\n
    ORDER_TYPE: MARKET or LIMIT\n
    QUANTITY: Order quantity (positive number)\n
    """
    # Normalize input strings
    symbol = symbol.upper().strip()
    side = side.upper()
    order_type = order_type.upper()

    # Pre-validation for price before constructing request
    if order_type == "LIMIT":
        if price is None:
            click.secho(
                "Error: --price option is required when using LIMIT order type.",
                fg="red",
                bold=True,
                err=True,
            )
            raise click.UsageError("Missing --price option for LIMIT order.")
        if price <= 0:
            click.secho(
                f"Error: Price must be a positive number. Got {price}.",
                fg="red",
                bold=True,
                err=True,
            )
            raise click.UsageError("Price must be greater than zero.")
            
    if quantity <= 0:
        click.secho(
            f"Error: Quantity must be a positive number. Got {quantity}.",
            fg="red",
            bold=True,
            err=True,
        )
        raise click.UsageError("Quantity must be greater than zero.")

    # 1. Print order request summary
    click.secho("\n=== Order Request Summary ===", fg="cyan", bold=True)
    click.echo(f"  Symbol:     {symbol}")
    click.echo(f"  Side:       {side}")
    click.echo(f"  Type:       {order_type}")
    click.echo(f"  Quantity:   {quantity}")
    if order_type == "LIMIT":
        click.echo(f"  Price:      {price}")
    click.echo("=============================\n")

    # Load and check credentials
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        click.secho(
            "Error: BINANCE_API_KEY or BINANCE_API_SECRET not found in environment.\n"
            "Please configure them in your .env file.",
            fg="red",
            bold=True,
            err=True,
        )
        logger.error("Execution failed: Missing API credentials in .env file.")
        raise click.ClickException("Missing API credentials.")

    try:
        # Initialize client and place order
        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )

        # Parse key fields
        order_id = response.get("orderId")
        status = response.get("status")
        executed_qty = response.get("executedQty", "0")
        avg_price = response.get("avgPrice", "0.0")
        
        # Display success message
        click.secho("Success: Order placed successfully!", fg="green", bold=True)
        
        # 2. Print order response details
        click.secho("\n=== Order Response Details ===", fg="cyan", bold=True)
        click.echo(f"  Order ID:     {order_id}")
        click.echo(f"  Status:       {status}")
        click.echo(f"  Executed Qty: {executed_qty}")
        click.echo(f"  Avg Price:    {avg_price}")
        click.echo("==============================\n")
        
        logger.info(
            f"Successfully executed trade: {symbol} {side} {order_type} | "
            f"OrderId: {order_id} | Status: {status} | ExecutedQty: {executed_qty}"
        )

    except BinanceValidationError as e:
        click.secho(f"Validation Error: {e}", fg="red", bold=True, err=True)
        logger.error(f"Validation failure: {e}")
    except BinanceAPIError as e:
        click.secho(f"API Error: {e}", fg="red", bold=True, err=True)
        # Detailed error logged in client
    except BinanceNetworkError as e:
        click.secho(f"Network Error: {e}", fg="red", bold=True, err=True)
        # Detailed error logged in client
    except Exception as e:
        click.secho(f"An unexpected error occurred: {e}", fg="red", bold=True, err=True)
        logger.exception("Unexpected system exception.")

if __name__ == "__main__":
    place_order_cli()
